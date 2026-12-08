# TASKS — AgentSphere AI

Last updated: 2026-12-08 (Europe/Brussels)

## Current priority (mandatory)

1. Boot API+UI and run `scripts/capture_screenshots.mjs` (OBJ-02/05/10 evidence).
2. Add MCP config in Cursor and record one authorized tool call (OBJ-08).
3. Provide personal LLM API key for one non-mock run (OBJ-06) — blocked until authorized.
4. Restore Docker Desktop engine; `docker compose up --build` smoke test (OBJ-11).
5. Install Helm/Terraform CLIs or document portable alternatives; validate manifests (OBJ-11).
6. Kaggle ticket-classification evaluation (OBJ-12).
7. Complete publishing controller dry-run matrix (OBJ-01 close-out).

## Next step after context reset

Read `docs/PROJECT_STATUS.md`, `docs/audit/PROJECT_AUDIT.md`, `docs/requirements-traceability.md`, `TASKS.md`, Git status and latest pytest results. Continue highest incomplete mandatory objective with evidence.

## Done this audit sprint

- Requirements traceability + full project audit + status report.
- Approvals UI, knowledge RAG API, React Flow workflows, conversations supervisor UI.
- Approval bypass tests, RAG tests, MCP tool tests (mcp upgraded to 1.12.4).
- Dependabot, security workflow, PR template, CONTRIBUTING, K8s deployment manifest.
- Screenshot capture script; MCP connection doc.

## Blockers

- Docker Desktop engine not available (`dockerDesktopLinuxEngine` missing).
- Helm and Terraform CLIs not installed.
- No external LLM API credits/keys assumed.
- Figma account design not verified.
