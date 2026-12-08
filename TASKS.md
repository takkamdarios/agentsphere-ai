# TASKS — AgentSphere AI

Last updated: 2026-12-08 (Europe/Brussels)

## Current priority (mandatory)

1. Capture running UI screenshots for dashboard/builder/timeline (objectives 2/5 evidence).
2. Connect MCP server to Cursor and record authorized tool-call evidence (objective 8).
3. Wire live provider run when a personal API key is available (objective 6).
4. Approval center UI + bypass negative tests (objective 10).
5. Start Docker Desktop; validate Compose then local Kubernetes (objective 11).
6. Finish publishing controller dry-run matrix (weekday/DST/offline) for objective 1 close-out.

## Next step after context reset

Read this file, `ROADMAP.md`, `docs/objectives.md`, `SECURITY.md`, Git status and latest pytest results. Continue with the highest incomplete mandatory objective without rewriting stable foundations.

## Done this session

- Created public repo `takkamdarios/agentsphere-ai` with develop branch, issues and milestone.
- Scaffolded frontend/, backend/, mcp-server/, infrastructure/, docs/, CI.
- Implemented auth/RBAC, agents API, approvals, audit, mock LLM, UI shell.
- Added Alembic initial migration and synthetic MCP tools.
- Backend tests: `pytest -q` → 5 passed. Frontend `npm run build` succeeded.
- API verified: `/health`, login, seeded agents, mock run, `/orchestration/weekly-it-health`.
- LangGraph supervisor + IT Support + Application Owner workflow recorded.
- Private publishing controller installed under `%USERPROFILE%\.agentsphere-portfolio\publishing` (Task Scheduler: PortfolioPublishController).

## Blockers

- Docker Desktop WSL distro reported stopped — Compose/K8s verification deferred.
- Helm and Terraform CLIs not installed on host.
- No external LLM API credits assumed; mock provider used until keys are supplied.
- Figma MCP / account design verification not yet performed.
