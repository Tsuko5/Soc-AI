"""
SOC-AI — LLM Triage Agent (Ollama — 100% local, gratuit)
Polls SQLite for alerts without LLM analysis,
calls Ollama HTTP API, and enriches the alert row.

Modèles recommandés (du plus léger au plus puissant) :
  - llama3.2      (~2 GB RAM)   ← défaut, tourne sur tout
  - mistral       (~4 GB RAM)   ← meilleure qualité
  - llama3.1:8b   (~5 GB RAM)   ← très bon
  - llama3.1:70b  (~40 GB RAM)  ← qualité maximale (GPU requis)

Lancer Ollama : ollama pull llama3.2 && ollama serve
"""
import json
import logging
import os
import sys
import time

import requests

sys.path.insert(0, "/app")
from db import get_conn, init_db

OLLAMA_URL    = os.getenv("OLLAMA_URL",    "http://ollama:11434")
MODEL         = os.getenv("LLM_MODEL",     "llama3.2")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "3"))
MAX_TOKENS    = 512
TIMEOUT       = 60  # secondes

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [LLM_AGENT] %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a senior SOC analyst. Analyze the security alert below and return ONLY
a valid JSON object — no markdown, no explanation, no extra text — with exactly
these fields:
- severity:            CRITICAL | HIGH | MEDIUM | LOW | INFO
- attack_type:         string (MITRE ATT&CK technique name if applicable)
- mitre_id:            string (e.g. "T1110.001") or null
- confidence:          integer 0-100
- summary:             string, max 2 sentences in French
- recommendation:      string, concrete action, max 2 sentences in French
- false_positive_risk: LOW | MEDIUM | HIGH
"""


def wait_for_ollama(max_retries: int = 30) -> bool:
    """Wait until Ollama is ready (useful on container startup)."""
    for i in range(max_retries):
        try:
            r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
            if r.status_code == 200:
                logger.info(f"Ollama ready at {OLLAMA_URL}")
                return True
        except Exception:
            pass
        logger.info(f"Waiting for Ollama… ({i+1}/{max_retries})")
        time.sleep(5)
    return False


def ensure_model_pulled() -> None:
    """Pull the model if not already present."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        models = [m["name"] for m in r.json().get("models", [])]
        if not any(MODEL in m for m in models):
            logger.info(f"Pulling model {MODEL} (first run — may take a few minutes)…")
            requests.post(
                f"{OLLAMA_URL}/api/pull",
                json={"name": MODEL, "stream": False},
                timeout=600,
            )
            logger.info(f"Model {MODEL} ready")
        else:
            logger.info(f"Model {MODEL} already present")
    except Exception as exc:
        logger.warning(f"Could not check/pull model: {exc}")


def call_llm(alert: dict, event: dict) -> tuple[dict, str]:
    """Call Ollama and return the parsed JSON triage result."""
    user_content = f"""\
Sigma Rule Triggered : {alert['rule_id']} — {alert['rule_name']}
Severity (Sigma)     : {alert['sigma_severity']}
Timestamp            : {event.get('timestamp', 'unknown')}
Source IP            : {event.get('source_ip', 'unknown')}
User                 : {event.get('user', 'N/A')}
Action               : {event.get('action', 'unknown')}
Source type          : {event.get('source_type', 'unknown')}
Raw log              : {event.get('raw_log', '')[:500]}
"""
    payload = {
        "model":  MODEL,
        "prompt": f"{SYSTEM_PROMPT}\n\nUser: {user_content}",
        "stream": False,
        "options": {
            "temperature": 0.1,   # low temp = more deterministic JSON
            "num_predict": MAX_TOKENS,
        },
    }

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        raw_text = response.json().get("response", "").strip()

        # Strip markdown fences if any
        if "```" in raw_text:
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]

        # Extract the JSON object even if there's surrounding text
        start = raw_text.find("{")
        end   = raw_text.rfind("}") + 1
        if start != -1 and end > start:
            raw_text = raw_text[start:end]

        return json.loads(raw_text), raw_text

    except json.JSONDecodeError as exc:
        logger.error(f"JSON decode error: {exc} — raw: {raw_text[:200]}")
        return _fallback(alert), ""
    except requests.exceptions.Timeout:
        logger.error(f"Ollama timeout after {TIMEOUT}s — model may be loading")
        return _fallback(alert), ""
    except Exception as exc:
        logger.error(f"LLM call failed: {exc}")
        return _fallback(alert), ""


def _fallback(alert: dict) -> dict:
    """Return a safe fallback when the LLM call fails."""
    return {
        "severity":            alert.get("sigma_severity", "MEDIUM"),
        "attack_type":         alert.get("rule_name", "Unknown"),
        "mitre_id":            None,
        "confidence":          50,
        "summary":             "Analyse LLM indisponible. Vérification manuelle requise.",
        "recommendation":      "Examiner le log brut et appliquer les procédures standard.",
        "false_positive_risk": "MEDIUM",
    }


def run_agent() -> None:
    """Main loop: enrich unanalysed alerts."""
    conn = get_conn()
    while True:
        try:
            rows = conn.execute(
                """SELECT a.*, e.timestamp, e.source_ip, e.user,
                          e.action, e.source_type, e.raw_log
                   FROM alerts a
                   LEFT JOIN events e ON a.event_id = e.id
                   WHERE a.severity IS NULL
                   ORDER BY a.id ASC
                   LIMIT 10"""
            ).fetchall()

            for row in rows:
                alert = dict(row)
                logger.info(f"Triaging alert_id={alert['id']} rule={alert['rule_id']}")
                result, raw = call_llm(alert, alert)
                conn.execute(
                    """UPDATE alerts SET
                        severity            = :severity,
                        attack_type         = :attack_type,
                        mitre_id            = :mitre_id,
                        confidence          = :confidence,
                        summary             = :summary,
                        recommendation      = :recommendation,
                        false_positive_risk = :false_positive_risk,
                        llm_raw             = :llm_raw
                       WHERE id = :id""",
                    {**result, "llm_raw": raw, "id": alert["id"]},
                )
                conn.commit()
                logger.info(
                    f"Alert {alert['id']} triaged → "
                    f"severity={result.get('severity')} "
                    f"confidence={result.get('confidence')}%"
                )

        except Exception as exc:
            logger.error(f"Agent error: {exc}")

        time.sleep(POLL_INTERVAL)


def main() -> None:
    if not wait_for_ollama():
        logger.error("Ollama not reachable — check that the ollama service is running")
        sys.exit(1)
    ensure_model_pulled()
    init_db()
    logger.info(f"LLM Triage Agent started — model={MODEL} via {OLLAMA_URL}")
    run_agent()


if __name__ == "__main__":
    main()
