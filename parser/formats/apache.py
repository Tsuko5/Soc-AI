"""SOC-AI — Apache / Nginx access log parser (Combined Log Format)."""
import re
from datetime import datetime
from typing import Optional

# Supports both Common and Combined Log Format. The URL is captured so that
# SQLi / path-traversal / scanner patterns survive into the raw_log field.
# 1.2.3.4 - - [29/Aug/2026:10:00:01 +0000] "GET /path HTTP/1.1" 200 1234 "-" "Mozilla/5.0"
_RE_COMBINED = re.compile(
    r'(?P<ip>[\d.]+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<url>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?:\d+|-)'          # bytes may be a literal '-'
    r'(?: "[^"]*" "[^"]*")?'                # referrer + user-agent optional
)


def parse_apache(line: str) -> Optional[dict]:
    """Parse one Combined Log Format line into a normalised Event dict."""
    m = _RE_COMBINED.search(line)
    if not m:
        return None

    action = f"HTTP_{m.group('method')}_{m.group('status')}"

    return {
        "timestamp":   _normalise_ts(m.group("ts")),
        "source_type": "APACHE",
        "source_ip":   m.group("ip"),
        "user":        None,
        "action":      action,
        "raw_log":     line,
    }


def _normalise_ts(raw: str) -> str:
    """Normalise Apache timestamp to ISO format."""
    try:
        dt = datetime.strptime(raw.split()[0], "%d/%b/%Y:%H:%M:%S")
        return dt.isoformat()
    except ValueError:
        return raw
