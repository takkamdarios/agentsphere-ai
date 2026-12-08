# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | Yes       |

## Reporting a vulnerability

Report security issues privately via GitHub Security Advisories on this repository.
Do not open public issues for credential leaks, authentication bypasses or injection vectors.

## Security invariants

- RBAC is enforced server-side (`user`, `creator`, `reviewer`, `administrator`).
- Controlled write tools require backend approval gates before effect.
- Agents cannot independently delete records, send external messages, alter infrastructure or run arbitrary commands.
- MCP tools are narrowly scoped; no unrestricted shell, SQL or credential access.
- Secrets belong in environment variables or secret managers — never in Git.
- Model and tool outputs are treated as untrusted input.
- Audit events record authentication, agent changes, runs and approval decisions.

## GDPR / EU AI Act posture (portfolio scope)

- Use synthetic or public data only.
- Minimize personal data in logs and screenshots.
- Keep human oversight for sensitive actions.
- Document limitations and evaluation methodology in `docs/`.
