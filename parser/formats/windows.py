"""SOC-AI — Windows Event Log parser (XML export or simple text)."""
import re
from typing import Optional

# Regex for simple text representation: EventID, Source IP, Username
_RE_EVENT_ID  = re.compile(r"EventID[>: ]+(\d+)")
_RE_IP        = re.compile(r"IpAddress[>: ]+([0-9.]+)")
_RE_USER      = re.compile(r"SubjectUserName[>: ]+(\S+)")

EVENT_ACTIONS = {
    "4624": "LOGON_SUCCESS",
    "4625": "LOGON_FAILED",
    "4648": "EXPLICIT_CRED_LOGON",
    "4672": "SPECIAL_PRIVILEGES_ASSIGNED",
    "4720": "ACCOUNT_CREATED",
    "4732": "GROUP_MEMBER_ADDED",
    "4776": "CREDENTIAL_VALIDATION",
}


def parse_windows(line: str) -> Optional[dict]:
    """Parse one Windows Event Log line into a normalised Event dict."""
    eid_m = _RE_EVENT_ID.search(line)
    if not eid_m:
        return None

    eid    = eid_m.group(1)
    action = EVENT_ACTIONS.get(eid, f"WIN_EVENT_{eid}")
    ip_m   = _RE_IP.search(line)
    usr_m  = _RE_USER.search(line)

    from datetime import datetime, timezone
    return {
        "timestamp":   datetime.now(timezone.utc).isoformat(),
        "source_type": "WINDOWS",
        "source_ip":   ip_m.group(1) if ip_m else None,
        "user":        usr_m.group(1) if usr_m else None,
        "action":      action,
        "raw_log":     line,
    }
