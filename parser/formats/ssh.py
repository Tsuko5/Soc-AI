"""SOC-AI — SSH / auth.log parser."""
import re
from datetime import datetime
from typing import Optional

# Aug 29 10:23:01 host sshd[1234]: Failed password for root from 1.2.3.4 port 22 ssh2
_RE_FAILED = re.compile(
    r"(?P<ts>\w{3}\s+\d+\s+\d+:\d+:\d+).*?sshd.*?Failed password for (?:invalid user )?(?P<user>\S+) from (?P<ip>[\d.]+)"
)
# Accepted password / publickey
_RE_ACCEPTED = re.compile(
    r"(?P<ts>\w{3}\s+\d+\s+\d+:\d+:\d+).*?sshd.*?Accepted (?:password|publickey) for (?P<user>\S+) from (?P<ip>[\d.]+)"
)
# Invalid user
_RE_INVALID = re.compile(
    r"(?P<ts>\w{3}\s+\d+\s+\d+:\d+:\d+).*?sshd.*?Invalid user (?P<user>\S+) from (?P<ip>[\d.]+)"
)


def parse_ssh(line: str) -> Optional[dict]:
    """Parse one SSH auth.log line into a normalised Event dict."""
    for pattern, action in [
        (_RE_FAILED,   "AUTH_FAILED"),
        (_RE_ACCEPTED, "AUTH_SUCCESS"),
        (_RE_INVALID,  "INVALID_USER"),
    ]:
        m = pattern.search(line)
        if m:
            return {
                "timestamp":   _normalise_ts(m.group("ts")),
                "source_type": "SSH",
                "source_ip":   m.group("ip"),
                "user":        m.group("user"),
                "action":      action,
                "raw_log":     line,
            }
    return None


def _normalise_ts(raw: str) -> str:
    try:
        dt = datetime.strptime(f"2026 {raw.strip()}", "%Y %b %d %H:%M:%S")
        return dt.isoformat()
    except ValueError:
        return raw
