# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 1.x     | ✅ Yes    |

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.
Email: security@your-org.com (or open a private advisory on GitHub).

We'll respond within 72 hours.

## Responsible deployment

SOC-AI processes security logs that **may contain personal data** (IP addresses,
usernames, email addresses). Before deploying in production:

1. **Never send raw PII to a cloud LLM.** Anonymize or pseudonymize logs if they
   contain personal data before they reach the LLM agent.

2. **Data retention.** Configure log rotation with a maximum retention of 90 days
   to comply with GDPR Article 5(1)(e).

3. **Local inference.** The LLM runs locally via Ollama — no third-party API key
   is required and no log data is sent to any cloud provider. Store any
   secrets manager. Never commit it to Git.

4. **Network isolation.** Run SOC-AI on an internal network. The dashboard and API
   should not be exposed to the public internet without authentication.

5. **GDPR / RGPD.** If you process logs containing data from EU residents, you may
   need to conduct a DPIA (Data Protection Impact Assessment) per GDPR Article 35.
   Document your data flows and retention policies.

6. **SQLite backups.** The `/data/soc-ai.db` file contains all alerts. Back it up
   regularly and encrypt it at rest.
