# Contributing to SOC-AI

Thanks for your interest! Here's how to contribute.

## Ways to contribute

- 🔍 **New Sigma rules** — Add detection rules in `engine/rules/`
- 🔌 **New log parsers** — Add parsers in `parser/formats/`
- 🐛 **Bug fixes** — Open an issue first, then a PR
- 📖 **Documentation** — Improve README or add examples

## Setup for development

```bash
git clone https://github.com/your-org/soc-ai.git
cd soc-ai
python -m venv venv && source venv/bin/activate
pip install pytest ruff pyyaml watchdog requests fastapi uvicorn
cp .env.example .env   # pick your local Ollama model (no API key needed)
pytest tests/ -v
```

## Submitting a PR

1. Fork the repo
2. Create a branch: `git checkout -b feature/my-sigma-rule`
3. Write tests for your changes
4. Run `ruff check .` and `pytest tests/` — both must pass
5. Open a PR against `main` with a clear description

## Adding a Sigma rule

Add a new YAML document in `engine/rules/sigma_rules.yml` following the existing format:

```yaml
title: My New Rule
id: CAT-004
status: stable
description: What this rule detects.
logsource:
    product: linux
detection:
    keywords:
        - "suspicious_pattern"
    condition: keywords
severity: HIGH
tags:
    - attack.tactic
    - attack.tXXXX
```

Then add a test in `tests/test_soc.py`.

## Code style

- Python: PEP8 via `ruff`
- Docstrings on all public functions
- No secrets hardcoded — use `.env`
