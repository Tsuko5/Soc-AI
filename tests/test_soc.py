"""
SOC-AI — Unit tests for parser formats and Sigma engine.
Run with: pytest tests/ -v
"""
# ruff: noqa: E402
import os
import sys

ROOT   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARSER = os.path.join(ROOT, "parser")
ENGINE = os.path.join(ROOT, "engine")

for p in [ROOT, PARSER, ENGINE]:
    sys.path.insert(0, p)

from formats.ssh import parse_ssh  # noqa: E402
from formats.apache import parse_apache  # noqa: E402
from formats.windows import parse_windows  # noqa: E402


# ── SSH Parser ────────────────────────────────────────────────────────────────

def test_ssh_failed_password():
    line = "Aug 29 10:23:01 host sshd[1234]: Failed password for root from 192.168.1.1 port 22 ssh2"
    event = parse_ssh(line)
    assert event is not None
    assert event["source_type"] == "SSH"
    assert event["action"] == "AUTH_FAILED"
    assert event["source_ip"] == "192.168.1.1"
    assert event["user"] == "root"


def test_ssh_accepted():
    line = "Aug 29 10:23:01 host sshd[1234]: Accepted password for alice from 10.0.0.5 port 22 ssh2"
    event = parse_ssh(line)
    assert event is not None
    assert event["action"] == "AUTH_SUCCESS"
    assert event["user"] == "alice"


def test_ssh_invalid_user():
    line = "Aug 29 10:23:01 host sshd[1234]: Invalid user admin from 1.2.3.4 port 22"
    event = parse_ssh(line)
    assert event is not None
    assert event["action"] == "INVALID_USER"


def test_ssh_no_match():
    assert parse_ssh("Some unrelated log line") is None


# ── Apache Parser ─────────────────────────────────────────────────────────────

def test_apache_access():
    line = '1.2.3.4 - - [29/Aug/2026:10:00:01 +0000] "GET /index.html HTTP/1.1" 200 1234 "-" "Mozilla/5.0"'
    event = parse_apache(line)
    assert event is not None
    assert event["source_type"] == "APACHE"
    assert event["source_ip"] == "1.2.3.4"


def test_apache_no_match():
    assert parse_apache("not an apache log") is None


# ── Windows Parser ────────────────────────────────────────────────────────────

def test_windows_4672():
    line = "EventID: 4672 IpAddress: 192.168.0.1 SubjectUserName: SYSTEM"
    event = parse_windows(line)
    assert event is not None
    assert event["source_type"] == "WINDOWS"
    assert event["action"] == "SPECIAL_PRIVILEGES_ASSIGNED"


def test_windows_4720():
    line = "EventID: 4720 IpAddress: 192.168.0.5 SubjectUserName: hacker"
    event = parse_windows(line)
    assert event is not None
    assert event["action"] == "ACCOUNT_CREATED"


def test_windows_no_match():
    assert parse_windows("no event id here") is None


# ── Sigma Rules ───────────────────────────────────────────────────────────────

def test_sigma_rules_load():
    import yaml  # noqa: PLC0415
    rules_path = os.path.join(ROOT, "engine", "rules", "sigma_rules.yml")
    rules = []
    with open(rules_path) as f:
        for doc in yaml.safe_load_all(f):
            if doc:
                rules.append(doc)
    assert len(rules) == 10
    ids = [r.get("id") for r in rules]
    for eid in ["SSH-001", "SSH-002", "WEB-001", "WIN-001", "NET-001"]:
        assert eid in ids


def test_engine_root_ssh_match():
    import yaml  # noqa: PLC0415
    from engine.engine import match_event  # noqa: PLC0415
    rules_path = os.path.join(ROOT, "engine", "rules", "sigma_rules.yml")
    rules = []
    with open(rules_path) as f:
        for doc in yaml.safe_load_all(f):
            if doc:
                rules.append(doc)
    event = {
        "source_type": "SSH", "action": "AUTH_FAILED",
        "user": "root", "source_ip": "1.2.3.4",
        "raw_log": "Failed password for root from 1.2.3.4 port 22",
    }
    matched = match_event(event, rules)
    assert matched is not None
    assert matched["id"] == "SSH-002"


def test_engine_sqli_match():
    import yaml  # noqa: PLC0415
    from engine.engine import match_event  # noqa: PLC0415
    rules_path = os.path.join(ROOT, "engine", "rules", "sigma_rules.yml")
    rules = []
    with open(rules_path) as f:
        for doc in yaml.safe_load_all(f):
            if doc:
                rules.append(doc)
    event = {
        "source_type": "APACHE", "action": "HTTP_GET_200",
        "user": None, "source_ip": "5.5.5.5",
        "raw_log": "GET /search?q=union select 1,2,3 HTTP/1.1",
    }
    matched = match_event(event, rules)
    assert matched is not None
    assert matched["id"] == "WEB-001"


# ── Regression tests for engine/parser fixes ─────────────────────────────────

def _load_rules():
    import yaml  # noqa: PLC0415
    rules_path = os.path.join(ROOT, "engine", "rules", "sigma_rules.yml")
    with open(rules_path) as f:
        return [doc for doc in yaml.safe_load_all(f) if doc]


def test_engine_matches_normalised_action_ssh003():
    """SSH-003 keyword 'AUTH_SUCCESS' lives in the normalised action, not the
    raw log — matching must look at the action field too."""
    from engine.engine import match_event  # noqa: PLC0415
    event = {
        "source_type": "SSH", "action": "AUTH_SUCCESS",
        "user": "alice", "source_ip": "8.8.8.8",
        "raw_log": "Accepted password for alice from 8.8.8.8 port 22 ssh2",
    }
    matched = match_event(event, _load_rules())
    assert matched is not None
    assert matched["id"] == "SSH-003"


def test_engine_single_failed_auth_is_not_brute_force():
    """A single failed non-root auth must NOT raise a Brute Force alert."""
    from engine.engine import match_event, _bf_window  # noqa: PLC0415
    _bf_window.clear()
    event = {
        "source_type": "SSH", "action": "AUTH_FAILED",
        "user": "bob", "source_ip": "9.9.9.9",
        "raw_log": "Failed password for bob from 9.9.9.9 port 22 ssh2",
    }
    matched = match_event(event, _load_rules())
    assert matched is None


def test_engine_windows_sam_access_critical():
    """WIN-003 keyword 'SPECIAL_PRIVILEGES_ASSIGNED' is a normalised action."""
    from engine.engine import match_event  # noqa: PLC0415
    event = {
        "source_type": "WINDOWS", "action": "SPECIAL_PRIVILEGES_ASSIGNED",
        "user": "SYSTEM", "source_ip": None,
        "raw_log": "EventID: 4672 SubjectUserName: SYSTEM",
    }
    matched = match_event(event, _load_rules())
    assert matched is not None
    assert matched["severity"] == "CRITICAL"


def test_apache_zero_bytes_and_common_format():
    """Lines with '-' bytes or no referrer/UA must still parse."""
    line = '1.2.3.4 - - [29/Aug/2026:10:00:01 +0000] "GET /a HTTP/1.1" 404 -'
    event = parse_apache(line)
    assert event is not None
    assert event["source_ip"] == "1.2.3.4"


def test_apache_sqli_survives_into_raw():
    line = ('7.7.7.7 - - [29/Aug/2026:10:00:01 +0000] '
            '"GET /?q=union select 1,2 HTTP/1.1" 200 10 "-" "curl/8"')
    event = parse_apache(line)
    assert event is not None
    from engine.engine import match_event  # noqa: PLC0415
    matched = match_event(event, _load_rules())
    assert matched is not None
    assert matched["id"] == "WEB-001"
