"""
SOC-AI — Sigma Detection Engine
Polls SQLite for unprocessed events, applies Sigma rules,
and writes matched alerts back to the DB.
"""
import logging
import os
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Optional

import yaml

sys.path.insert(0, "/app")
from db import get_conn, init_db

RULES_PATH = os.getenv("RULES_PATH", "/app/rules/sigma_rules.yml")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "2"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [ENGINE] %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def load_rules(path: str) -> list[dict]:
    """Load all Sigma rules from a multi-document YAML file."""
    rules = []
    with open(path, "r") as fh:
        for doc in yaml.safe_load_all(fh):
            if doc:
                rules.append(doc)
    logger.info(f"Loaded {len(rules)} Sigma rules from {path}")
    return rules


# ── Brute-force counters ─────────────────────────────────────────────────────
_bf_window: dict[str, list[datetime]] = defaultdict(list)  # ip → timestamps
BF_THRESHOLD = 5
BF_WINDOW_SEC = 60

_port_scan_window: dict[str, list[datetime]] = defaultdict(list)
PORT_SCAN_THRESHOLD = 20
PORT_SCAN_WINDOW_SEC = 5


def _is_brute_force(event: dict) -> bool:
    if event["source_type"] != "SSH" or event["action"] != "AUTH_FAILED":
        return False
    ip = event["source_ip"] or "unknown"
    now = datetime.now(timezone.utc)
    _bf_window[ip] = [
        t for t in _bf_window[ip]
        if (now - t).total_seconds() < BF_WINDOW_SEC
    ]
    _bf_window[ip].append(now)
    return len(_bf_window[ip]) >= BF_THRESHOLD


def _is_root_ssh(event: dict) -> bool:
    return (
        event["source_type"] == "SSH"
        and event.get("user") == "root"
        and event["action"] in ("AUTH_FAILED", "AUTH_SUCCESS")
    )


def _match_keywords(raw: str, keywords: list) -> bool:
    raw_lower = raw.lower()
    return any(kw.lower() in raw_lower for kw in keywords)


def match_event(event: dict, rules: list[dict]) -> Optional[dict]:
    """
    Return the first matching Sigma rule for an event, or None.
    Returns the rule dict augmented with the event context.
    """
    action = event.get("action", "") or ""
    source = event.get("source_type", "") or ""
    # Search keywords against the raw log AND the normalised fields, so rules
    # written against normalised action names (e.g. "AUTH_SUCCESS",
    # "SPECIAL_PRIVILEGES_ASSIGNED") match even though those strings never
    # appear verbatim in the original raw log line.
    raw = " ".join([
        (event.get("raw_log") or ""),
        action,
        source,
        (event.get("user") or ""),
    ]).lower()

    for rule in rules:
        rid   = rule.get("id", "")
        det   = rule.get("detection", {})
        kws   = det.get("keywords", [])
        ev_id = det.get("event_id")

        # Stateful rules are evaluated ONLY through their dedicated logic —
        # never through the generic keyword branch below. Brute force must
        # require the threshold (>5/60s), not fire on a single failed auth.
        if rid == "SSH-001":
            if _is_brute_force(event):
                return rule
            continue
        if rid == "SSH-002":
            if _is_root_ssh(event):
                return rule
            continue

        # Windows event ID rules
        if ev_id and source == "WINDOWS":
            if str(ev_id) in raw or action.endswith(f"_{ev_id}"):
                return rule

        # Keyword rules
        if kws and _match_keywords(raw, kws):
            return rule

    return None


def run_engine(rules: list[dict]) -> None:
    """Main loop: poll DB, match events, write alerts."""
    conn = get_conn()
    # Resume from the highest event already turned into an alert, so a restart
    # does not re-scan and duplicate alerts for events processed previously.
    row = conn.execute("SELECT MAX(event_id) AS m FROM alerts").fetchone()
    last_id = row["m"] or 0
    logger.info(f"Resuming from event_id > {last_id}")

    while True:
        try:
            rows = conn.execute(
                "SELECT * FROM events WHERE id > ? ORDER BY id ASC LIMIT 100",
                (last_id,),
            ).fetchall()

            for row in rows:
                event = dict(row)
                last_id = event["id"]
                matched = match_event(event, rules)
                if matched:
                    # Idempotency guard: never create the same alert twice.
                    exists = conn.execute(
                        "SELECT 1 FROM alerts WHERE event_id = ? AND rule_id = ?",
                        (event["id"], matched.get("id", "UNKNOWN")),
                    ).fetchone()
                    if exists:
                        continue
                    conn.execute(
                        """INSERT INTO alerts
                           (event_id, rule_id, rule_name, sigma_severity)
                           VALUES (?, ?, ?, ?)""",
                        (
                            event["id"],
                            matched.get("id", "UNKNOWN"),
                            matched.get("title", "Unknown Rule"),
                            matched.get("severity", "MEDIUM"),
                        ),
                    )
                    conn.commit()
                    logger.info(
                        f"ALERT [{matched.get('severity')}] {matched.get('title')} "
                        f"— event_id={event['id']} ip={event.get('source_ip')}"
                    )

        except Exception as exc:
            logger.error(f"Engine error: {exc}")

        time.sleep(POLL_INTERVAL)


def main() -> None:
    init_db()
    rules = load_rules(RULES_PATH)
    logger.info("Sigma engine started — polling for events…")
    run_engine(rules)


if __name__ == "__main__":
    main()
