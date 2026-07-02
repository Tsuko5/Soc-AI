"""
SOC-AI — Shared SQLite database initialization.
"""
import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "/data/soc-ai.db")


def get_conn() -> sqlite3.Connection:
    # timeout: wait up to 30s for a lock instead of raising immediately.
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    # WAL lets one writer and many readers work concurrently — essential here
    # because parser, engine, llm_agent and api all hit the same SQLite file.
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def init_db() -> None:
    """Create tables if they do not exist."""
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   TEXT    NOT NULL,
            source_type TEXT    NOT NULL,
            source_ip   TEXT,
            user        TEXT,
            action      TEXT,
            raw_log     TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id            INTEGER REFERENCES events(id),
            rule_id             TEXT    NOT NULL,
            rule_name           TEXT    NOT NULL,
            sigma_severity      TEXT    NOT NULL,
            severity            TEXT,
            attack_type         TEXT,
            mitre_id            TEXT,
            confidence          INTEGER,
            summary             TEXT,
            recommendation      TEXT,
            false_positive_risk TEXT,
            llm_raw             TEXT,
            created_at          TEXT    DEFAULT (datetime('now'))
        );

        CREATE INDEX IF NOT EXISTS idx_alerts_severity   ON alerts(severity);
        CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at);
    """)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"DB initialized at {DB_PATH}")
