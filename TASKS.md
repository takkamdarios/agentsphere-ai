# TASKS — AgentSphere AI

Last updated: 2026-12-08 (Europe/Brussels)

## Current priority (mandatory)

1. Confirm CI green after first push (objective 1 remaining evidence).
2. Boot API + UI locally and capture dashboard/builder screenshots (objectives 4/5 evidence).
3. Implement LangGraph supervisor multi-agent recorded workflow (objective 7).
4. Verify MCP stdio connection from Cursor (objective 8).
5. Wire live provider run when a personal API key is available (objective 6).
6. Start Docker Desktop; validate Compose then local Kubernetes (objective 11).

## Next step after context reset

Read this file, `ROADMAP.md`, `docs/objectives.md`, `SECURITY.md`, Git status and latest pytest results. Continue with the highest incomplete mandatory objective without rewriting stable foundations.

## Done this session

- Created public repo `takkamdarios/agentsphere-ai` with develop branch, issues and milestone.
- Scaffolded frontend/, backend/, mcp-server/, infrastructure/, docs/, CI.
- Implemented auth/RBAC, agents API, approvals, audit, mock LLM, UI shell.
- Added Alembic initial migration and synthetic MCP tools.
- Backend tests: `pytest -q` → 4 passed. Frontend `npm run build` succeeded.
- Private publishing controller installed under `%USERPROFILE%\.agentsphere-portfolio\publishing`.

## Blockers

- Docker Desktop WSL distro reported stopped — Compose/K8s verification deferred.
- Helm and Terraform CLIs not installed on host.
- No external LLM API credits assumed; mock provider used until keys are supplied.
- Figma MCP / account design verification not yet performed.
