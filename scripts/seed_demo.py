"""
SOC-AI — Demo seeder.

Populates the database with realistic, already-triaged alerts so the dashboard
looks alive on first launch — no Ollama required. Perfect for a portfolio demo.

Usage (from the repo root):
    DB_PATH=./soc-ai.db python scripts/seed_demo.py
    # or inside Docker:  docker compose exec api python /app/../scripts/seed_demo.py

Re-running is safe: it clears previously seeded demo rows first.
"""
import os
import random
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_conn, init_db  # noqa: E402

# (source_type, source_ip, user, action, raw_log, rule_id, rule_name,
#  sigma_severity, severity, attack_type, mitre_id, confidence, summary,
#  recommendation, false_positive_risk)
SAMPLES = [
    ("WINDOWS", "10.0.4.51", "SYSTEM", "SPECIAL_PRIVILEGES_ASSIGNED",
     "EventID: 4672 IpAddress: 10.0.4.51 SubjectUserName: SYSTEM",
     "WIN-001", "Windows Privilege Escalation", "CRITICAL", "CRITICAL",
     "Privilege Escalation", "T1068", 96,
     "Attribution de privileges speciaux a une nouvelle session sur 10.0.4.51. "
     "Comportement coherent avec une escalade de privileges.",
     "Isoler l'hote immediatement et verifier les comptes a privileges recemment modifies.",
     "LOW"),
    ("SSH", "45.83.12.9", "root", "AUTH_FAILED",
     "Failed password for root from 45.83.12.9 port 47122 ssh2",
     "SSH-001", "Brute Force SSH", "HIGH", "HIGH",
     "Brute Force", "T1110.001", 92,
     "28 tentatives d'authentification SSH echouees depuis 45.83.12.9 en moins d'une minute.",
     "Bloquer l'IP via iptables/fail2ban et verifier les connexions reussies recentes.",
     "LOW"),
    ("APACHE", "193.47.8.114", None, "HTTP_GET_200",
     '193.47.8.114 - - [.../...] "GET /search?q=union select 1,2,3 HTTP/1.1" 200 812 "-" "curl/8.4"',
     "WEB-001", "SQL Injection Attempt", "HIGH", "HIGH",
     "SQL Injection", "T1190", 88,
     "Motif d'injection SQL (union select) detecte dans une requete HTTP depuis 193.47.8.114.",
     "Verifier la validation des entrees cote applicatif et inspecter les logs de la base.",
     "MEDIUM"),
    ("WINDOWS", "172.16.9.7", "j.martin", "ACCOUNT_CREATED",
     "EventID: 4720 IpAddress: 172.16.9.7 SubjectUserName: j.martin",
     "WIN-002", "New User Account Created", "MEDIUM", "MEDIUM",
     "Persistence", "T1136.001", 71,
     "Creation d'un nouveau compte utilisateur sur 172.16.9.7 en dehors des heures ouvrees.",
     "Confirmer que la creation du compte est legitime aupres de l'equipe IT.",
     "MEDIUM"),
    ("APACHE", "193.47.8.114", None, "HTTP_GET_404",
     '193.47.8.114 - - [.../...] "GET /admin HTTP/1.1" 404 0 "-" "sqlmap/1.8"',
     "WEB-003", "HTTP Scanner Detected", "LOW", "LOW",
     "Reconnaissance", "T1595", 64,
     "User-Agent d'outil de scan (sqlmap) detecte depuis 193.47.8.114.",
     "Surveiller cette source ; envisager un blocage si l'activite persiste.",
     "MEDIUM"),
    ("SSH", "45.83.12.9", "admin", "INVALID_USER",
     "Invalid user admin from 45.83.12.9 port 47130",
     "SSH-003", "SSH Login from Unknown IP", "MEDIUM", "MEDIUM",
     "Valid Accounts", "T1078", 58,
     "Tentative de connexion SSH avec un utilisateur inconnu depuis une IP externe.",
     "Verifier la politique d'exposition SSH et restreindre l'acces par IP.",
     "MEDIUM"),
]


def seed():
    init_db()
    conn = get_conn()

    # Remove previously seeded demo rows (idempotent).
    conn.execute("DELETE FROM alerts WHERE rule_id LIKE '%' AND llm_raw = 'DEMO_SEED'")
    conn.commit()

    now = datetime.now(timezone.utc)
    inserted = 0
    for i in range(40):
        s = random.choice(SAMPLES)
        ts = (now - timedelta(minutes=random.randint(0, 24 * 60))).isoformat()
        cur = conn.execute(
            """INSERT INTO events (timestamp, source_type, source_ip, user, action, raw_log)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (ts, s[0], s[1], s[2], s[3], s[4]),
        )
        event_id = cur.lastrowid
        conf = max(40, min(99, s[11] + random.randint(-6, 6)))
        conn.execute(
            """INSERT INTO alerts
               (event_id, rule_id, rule_name, sigma_severity, severity, attack_type,
                mitre_id, confidence, summary, recommendation, false_positive_risk, llm_raw)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'DEMO_SEED')""",
            (event_id, s[5], s[6], s[7], s[8], s[9], s[10], conf, s[12], s[13], s[14]),
        )
        inserted += 1

    conn.commit()
    conn.close()
    print(f"Seeded {inserted} demo alerts. Open the dashboard at http://localhost:3000")


if __name__ == "__main__":
    seed()
