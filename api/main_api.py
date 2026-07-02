"""
SOC-AI — FastAPI Backend
Exposes REST endpoints consumed by the React dashboard.
"""
import sys
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

sys.path.insert(0, "/app")
from db import get_conn, init_db

app = FastAPI(title="SOC-AI API", version="1.0.0", docs_url="/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


# ── Health ───────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


# ── Alerts ───────────────────────────────────────────────────────────────────

@app.get("/alerts")
def list_alerts(
    severity: Optional[str] = Query(None, description="Filter by severity"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """Return paginated list of alerts, newest first."""
    conn = get_conn()
    params: list = []
    where = "WHERE 1=1"
    if severity:
        where += " AND a.severity = ?"
        params.append(severity.upper())

    rows = conn.execute(
        f"""SELECT a.*, e.source_ip, e.user, e.action, e.source_type, e.raw_log,
                   e.timestamp AS event_timestamp
            FROM alerts a
            LEFT JOIN events e ON a.event_id = e.id
            {where}
            ORDER BY a.created_at DESC
            LIMIT ? OFFSET ?""",
        (*params, limit, offset),
    ).fetchall()

    total = conn.execute(
        f"SELECT COUNT(*) FROM alerts a {where}", params
    ).fetchone()[0]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "alerts": [dict(r) for r in rows],
    }


@app.get("/alerts/{alert_id}")
def get_alert(alert_id: int):
    conn = get_conn()
    row = conn.execute(
        """SELECT a.*, e.source_ip, e.user, e.action, e.source_type, e.raw_log,
                  e.timestamp AS event_timestamp
           FROM alerts a
           LEFT JOIN events e ON a.event_id = e.id
           WHERE a.id = ?""",
        (alert_id,),
    ).fetchone()
    if not row:
        return JSONResponse(status_code=404, content={"error": "Alert not found"})
    return dict(row)


# ── Stats ────────────────────────────────────────────────────────────────────

@app.get("/stats")
def stats():
    """Aggregated posture data for the dashboard (last 24h + all-time)."""
    conn = get_conn()

    # Severity split over the last 24h. Using SQL-side datetime() avoids the
    # 'T' vs ' ' separator mismatch between ISO strings and stored timestamps.
    rows = conn.execute(
        """SELECT severity, COUNT(*) AS count
           FROM alerts
           WHERE created_at >= datetime('now', '-24 hours')
           GROUP BY severity"""
    ).fetchall()
    counts = {r["severity"]: r["count"] for r in rows}

    total_24h = conn.execute(
        "SELECT COUNT(*) FROM alerts WHERE created_at >= datetime('now','-24 hours')"
    ).fetchone()[0]

    all_time = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]

    pending = conn.execute(
        "SELECT COUNT(*) FROM alerts WHERE severity IS NULL"
    ).fetchone()[0]

    # Hourly timeline for the last 24h (total + high-severity overlay).
    tl_rows = conn.execute(
        """SELECT strftime('%H', created_at) AS hour,
                  COUNT(*) AS total,
                  SUM(CASE WHEN severity IN ('CRITICAL','HIGH') THEN 1 ELSE 0 END) AS threats
           FROM alerts
           WHERE created_at >= datetime('now','-24 hours')
           GROUP BY hour"""
    ).fetchall()
    by_hour = {r["hour"]: r for r in tl_rows}
    now_h = int(datetime.now(timezone.utc).strftime("%H"))
    timeline = []
    for i in range(23, -1, -1):
        h = f"{(now_h - i) % 24:02d}"
        r = by_hour.get(h)
        timeline.append({
            "hour":    f"{h}:00",
            "total":   r["total"] if r else 0,
            "threats": (r["threats"] or 0) if r else 0,
        })

    # Top attacking source IPs.
    top_sources = [
        dict(r) for r in conn.execute(
            """SELECT e.source_ip AS ip,
                      COUNT(*) AS count,
                      MAX(CASE a.severity
                            WHEN 'CRITICAL' THEN 5 WHEN 'HIGH' THEN 4
                            WHEN 'MEDIUM' THEN 3 WHEN 'LOW' THEN 2
                            ELSE 1 END) AS sev_rank
               FROM alerts a JOIN events e ON a.event_id = e.id
               WHERE e.source_ip IS NOT NULL
               GROUP BY e.source_ip
               ORDER BY count DESC
               LIMIT 5"""
        ).fetchall()
    ]
    rank_to_sev = {5: "CRITICAL", 4: "HIGH", 3: "MEDIUM", 2: "LOW", 1: "INFO"}
    for s in top_sources:
        s["severity"] = rank_to_sev.get(s.pop("sev_rank"), "INFO")

    # Top MITRE ATT&CK techniques observed.
    mitre = [
        dict(r) for r in conn.execute(
            """SELECT mitre_id, attack_type, COUNT(*) AS count
               FROM alerts
               WHERE mitre_id IS NOT NULL AND mitre_id != ''
               GROUP BY mitre_id
               ORDER BY count DESC
               LIMIT 6"""
        ).fetchall()
    ]

    return {
        "last_24h": {
            "CRITICAL": counts.get("CRITICAL", 0),
            "HIGH":     counts.get("HIGH", 0),
            "MEDIUM":   counts.get("MEDIUM", 0),
            "LOW":      counts.get("LOW", 0),
            "INFO":     counts.get("INFO", 0),
            "total":    total_24h,
        },
        "all_time":       all_time,
        "pending_triage": pending,
        "timeline":       timeline,
        "top_sources":    top_sources,
        "mitre":          mitre,
    }


# ── Export ───────────────────────────────────────────────────────────────────

@app.get("/export")
def export_alerts(severity: Optional[str] = None):
    """Export all (optionally filtered) alerts as JSON."""
    conn = get_conn()
    params: list = []
    where = "WHERE 1=1"
    if severity:
        where += " AND a.severity = ?"
        params.append(severity.upper())

    rows = conn.execute(
        f"""SELECT a.*, e.source_ip, e.user, e.action, e.source_type,
                   e.raw_log, e.timestamp AS event_timestamp
            FROM alerts a
            LEFT JOIN events e ON a.event_id = e.id
            {where}
            ORDER BY a.created_at DESC""",
        params,
    ).fetchall()

    data = [dict(r) for r in rows]
    return JSONResponse(
        content={"exported_at": datetime.now(timezone.utc).isoformat(), "alerts": data},
        headers={"Content-Disposition": "attachment; filename=soc-ai-export.json"},
    )


# ── Events (raw) ─────────────────────────────────────────────────────────────

@app.get("/events")
def list_events(limit: int = Query(100, ge=1, le=1000)):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]
