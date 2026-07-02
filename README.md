# 🛡️ SOC-AI

> **AI-powered Security Operations Center** — Automated L1 alert triage for SMBs using Sigma rules + a 100% local LLM (Ollama)

[![CI](https://github.com/your-org/soc-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/soc-ai/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://python.org)
[![React 18](https://img.shields.io/badge/react-18-22D3EE?logo=react)](https://react.dev)
[![Ollama](https://img.shields.io/badge/LLM-Ollama%20(local)-000000?logo=ollama)](https://ollama.com)
[![Docker](https://img.shields.io/badge/docker-compose-2496ED?logo=docker)](docker-compose.yml)

<p align="center">
  <img src="docs/dashboard-preview.svg" alt="SOC-AI dashboard — threat posture, 24h alert volume, severity split, top sources and live alert feed" width="100%">
</p>

<p align="center">
  <em>Live SOC console — computed threat posture, 24h alert volume, MITRE-tagged alert feed, and one-click LLM triage. 100% local, no API key.</em>
</p>

---

## 🎯 What is SOC-AI?

SOC-AI is an **open-source, self-hosted Security Operations Center** that automatically triages security alerts using:

- 📋 **Sigma rules** — Industry-standard detection (SSH brute force, SQLi, Windows privilege escalation…)
- 🤖 **LLM triage** — A local LLM served by [Ollama](https://ollama.com) qualifies each alert: severity, MITRE ATT&CK technique, and a concrete recommendation in French. **No cloud, no API key, no data leaves your machine.**
- 📊 **Real-time dashboard** — React UI with color-coded alerts, filters, and JSON export
- 🐳 **One-command deploy** — `docker-compose up` and you're live in under 5 minutes

**Built for:** SMBs and ETIs who can't afford Splunk but need real security visibility.

---

## ⚡ Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/your-org/soc-ai.git && cd soc-ai

# 2. (Optional) pick your local model — defaults to llama3.2, no API key needed
cp .env.example .env
# edit LLM_MODEL in .env if you want mistral / llama3.1:8b, etc.

# 3. Launch everything (Ollama is included as a service and pulls the model on first run)
docker-compose up --build

# 4. Open the dashboard
open http://localhost:3000

# 5. Drop a log file to trigger alerts
cp logs/auth.log /path/to/your/logs/
```

**That's it.** No API key, no cloud — everything runs locally via Ollama.
On first launch the LLM agent automatically pulls the model, so the first few
alerts may take a minute while the model downloads.

> 💡 **Running Ollama outside Docker?** Set `OLLAMA_URL=http://host.docker.internal:11434`
> in `.env` and remove the `ollama` service from `docker-compose.yml`.

### 🎬 Instant demo (no Ollama needed)

Want to see the dashboard fully populated in seconds — e.g. for a portfolio walkthrough?
Seed realistic, pre-triaged alerts directly into the database:

```bash
docker-compose up --build -d          # start the stack
docker-compose exec api python /app/seed_demo.py
open http://localhost:3000            # dashboard is now populated
```

Re-running the seeder is safe — it replaces the previous demo data.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    SOC-AI Pipeline                  │
│                                                     │
│  [Log Files]  →  [Parser]  →  [Sigma Engine]       │
│  SSH/Apache/       Python      10 rules             │
│  Windows           Watchdog    YAML/pySigma         │
│                                     │               │
│                              [SQLite DB]            │
│                                     │               │
│                         [LLM Triage Agent]          │
│                        Ollama (local LLM)           │
│                         severity + MITRE            │
│                         + recommendation            │
│                                     │               │
│                           [FastAPI]  →  [React]     │
│                           REST API      Dashboard   │
└─────────────────────────────────────────────────────┘
```

---

## ✨ Features

| Feature | Status |
|---------|--------|
| SSH log ingestion (auth.log) | ✅ |
| Apache/Nginx access log ingestion | ✅ |
| Windows Event Log ingestion | ✅ |
| 10 Sigma detection rules | ✅ |
| LLM triage (severity, MITRE, recommendation) | ✅ |
| Real-time dashboard with color-coded alerts | ✅ |
| Alert detail modal with full LLM analysis | ✅ |
| Severity filter + pagination | ✅ |
| JSON export | ✅ |
| Docker Compose one-command deploy | ✅ |
| GitHub Actions CI (lint + test + build) | ✅ |

---

## 🔍 Sigma Rules Included

| ID | Rule | Severity |
|----|------|----------|
| SSH-001 | Brute Force SSH (>5 failures / 60s) | 🔴 HIGH |
| SSH-002 | Direct root SSH login | 🔴 HIGH |
| SSH-003 | Login from unknown IP | 🟡 MEDIUM |
| WEB-001 | SQL Injection pattern | 🔴 HIGH |
| WEB-002 | Path Traversal (../) | 🟡 MEDIUM |
| WEB-003 | HTTP Scanner detected | 🔵 LOW |
| WIN-001 | Privilege Escalation (Event 4672) | 🚨 CRITICAL |
| WIN-002 | New account created (Event 4720) | 🟡 MEDIUM |
| WIN-003 | SAM registry access | 🚨 CRITICAL |
| NET-001 | Port scan detected | 🔴 HIGH |

---

## 🤖 LLM Triage Output

Each alert is enriched with:

```json
{
  "severity": "HIGH",
  "attack_type": "Brute Force SSH",
  "mitre_id": "T1110.001",
  "confidence": 92,
  "summary": "Tentative de brute force SSH détectée depuis 192.168.1.45. 27 tentatives échouées en 45 secondes.",
  "recommendation": "Bloquer immédiatement l'IP via iptables. Vérifier les logs des 6 dernières heures.",
  "false_positive_risk": "LOW"
}
```

---

## 🗂️ Project Structure

```
soc-ai/
├── docker-compose.yml       # Full orchestration
├── db.py                    # Shared SQLite schema
├── .env.example             # Environment variables template
├── parser/                  # Log ingestion module
│   ├── parser.py            # Watchdog file tailer
│   └── formats/             # SSH, Apache, Windows parsers
├── engine/                  # Sigma detection engine
│   ├── engine.py
│   └── rules/sigma_rules.yml
├── llm_agent/               # Ollama triage agent (local, no API key)
│   └── agent.py
├── api/                     # FastAPI REST backend
│   └── main_api.py
├── dashboard/               # React frontend
│   └── src/App.js
├── tests/                   # pytest unit tests
└── logs/                    # Drop log files here
```

---

## 🚀 Roadmap

- [ ] **v1.5** — Slack/Teams/PagerDuty webhook alerts
- [ ] **v1.5** — Cumulative risk score per source IP
- [ ] **v1.5** — 50 premium Sigma rules
- [ ] **v2.0** — NIS2 Compliance Dashboard (Article 21 measures)
- [ ] **v2.0** — Elastic/OpenSearch connector
- [ ] **v2.0** — Multi-tenant mode for MSSPs
- [ ] **v3.0** — Automatic response agent (IP block, quarantine)
- [ ] **v3.0** — MITRE ATT&CK heatmap visualization

---

## 🔒 Security & RGPD

> ⚠️ **Important:** Security logs may contain personal data (IP addresses, usernames).

- **Never send PII to a cloud LLM** — anonymize logs before processing if needed
- Data retention: configure a 90-day max rotation policy on your log files
- See [`SECURITY.md`](SECURITY.md) for responsible deployment guidelines
- See [`CONTRIBUTING.md`](CONTRIBUTING.md) to contribute rules or parsers

---

## 📄 License

MIT — See [LICENSE](LICENSE). Free to use, modify, and commercialize.

---

## 🙏 Built with

- [Ollama](https://ollama.com) + [Llama 3.2](https://ai.meta.com/blog/llama-3-2/) — local LLM triage engine (no API key, no cloud)
- [Sigma Rules](https://github.com/SigmaHQ/sigma) — Detection standard
- [MITRE ATT&CK](https://attack.mitre.org) — Threat framework
- [FastAPI](https://fastapi.tiangolo.com) — Backend API
- [React](https://react.dev) + [Tailwind CSS](https://tailwindcss.com) — Dashboard

---

*SOC-AI — Open Source — MIT License — Ynov Sophia-Antipolis B3 Cybersécurité — Juin 2026*
