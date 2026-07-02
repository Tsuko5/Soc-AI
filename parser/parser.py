"""
SOC-AI — Log Parser
Watches /logs for new lines and normalises them into the events table.
"""
import logging
import os
import sys
import time

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

sys.path.insert(0, "/app")
from db import get_conn, init_db
from formats.ssh import parse_ssh
from formats.apache import parse_apache
from formats.windows import parse_windows

LOG_DIR = os.getenv("LOG_DIR", "/logs")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [PARSER] %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

# Map filename patterns → parser functions
PARSERS = {
    "auth.log":    parse_ssh,
    "ssh":         parse_ssh,
    "access.log":  parse_apache,
    "apache":      parse_apache,
    "nginx":       parse_apache,
    "security":    parse_windows,
    "windows":     parse_windows,
}


def detect_parser(path: str):
    """Return the right parser based on filename."""
    name = os.path.basename(path).lower()
    for key, fn in PARSERS.items():
        if key in name:
            return fn
    return None


def tail_file(path: str, parser_fn) -> None:
    """Tail a file from its end, pushing new events to SQLite."""
    logger.info(f"Tailing {path}")
    conn = get_conn()
    try:
        with open(path, "r", errors="replace") as fh:
            fh.seek(0, 2)          # jump to EOF
            while True:
                line = fh.readline()
                if not line:
                    time.sleep(0.1)
                    continue
                line = line.rstrip("\n")
                if not line:
                    continue
                event = parser_fn(line)
                if event:
                    conn.execute(
                        """INSERT INTO events
                           (timestamp, source_type, source_ip, user, action, raw_log)
                           VALUES (:timestamp, :source_type, :source_ip,
                                   :user, :action, :raw_log)""",
                        event,
                    )
                    conn.commit()
                    logger.info(f"Event stored: {event['source_type']} | {event.get('source_ip')} | {event['action']}")
    except Exception as exc:
        logger.error(f"Error tailing {path}: {exc}")
    finally:
        conn.close()


class LogHandler(FileSystemEventHandler):
    """React to new log files appearing in LOG_DIR."""

    def on_created(self, event):
        if event.is_directory:
            return
        parser_fn = detect_parser(event.src_path)
        if parser_fn:
            import threading
            t = threading.Thread(
                target=tail_file,
                args=(event.src_path, parser_fn),
                daemon=True,
            )
            t.start()


def main() -> None:
    os.makedirs(LOG_DIR, exist_ok=True)
    init_db()
    logger.info(f"Watching {LOG_DIR} for log files…")

    # Start tailing existing files
    import threading
    for fname in os.listdir(LOG_DIR):
        fpath = os.path.join(LOG_DIR, fname)
        if os.path.isfile(fpath):
            parser_fn = detect_parser(fpath)
            if parser_fn:
                t = threading.Thread(
                    target=tail_file, args=(fpath, parser_fn), daemon=True
                )
                t.start()

    observer = Observer()
    observer.schedule(LogHandler(), LOG_DIR, recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
