# AgentSphere AI

[![CI](https://github.com/takkamdarios/agentsphere-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/takkamdarios/agentsphere-ai/actions/workflows/ci.yml)
[![Security](https://github.com/takkamdarios/agentsphere-ai/actions/workflows/security.yml/badge.svg)](https://github.com/takkamdarios/agentsphere-ai/actions/workflows/security.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Enterprise agent creation, orchestration and automation platform for a Belgian job-search portfolio.

**Repository:** https://github.com/takkamdarios/agentsphere-ai  
**Organization scenario:** EuroTrans Group (fictional European enterprise)  
**Strict verified objective score:** see [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) (partial work is not counted as complete)

![AgentSphere visual identity](design/wireframes/brand-mark.svg)

## Business problem

Staff waste time switching tools, searching documentation, reviewing incidents, licenses, project status and security alerts, then assembling repetitive reports. AgentSphere centralizes creation, sharing, execution and monitoring of governed AI agents.

## Target users

Application Owners, IT support engineers, project managers, business analysts, HR, security analysts, data analysts, department managers, AI developers and platform administrators.

## Features (current foundation)

- Sign-in with JWT authentication and RBAC (`user`, `creator`, `reviewer`, `administrator`)
- Agent marketplace, builder, conversations and execution timeline
- React Flow workflow editor with local validation
- Knowledge search with traceable `kb://` citations (lexical RAG)
- Deterministic mock LLM provider plus Grok / OpenAI-compatible / Ollama adapters
- Custom MCP server with narrowly scoped enterprise tools (+ automated tool tests)
- Backend-enforced approval center UI with audit events
- Docker Compose stack and expanding Kubernetes manifests
- Dependabot + gitleaks/Trivy security workflows

## Stack

Next.js, React, TypeScript, Tailwind CSS, Lucide, FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL/SQLite, Redis, LangGraph (orchestration expansion), MCP, Docker, GitHub Actions.

## Architecture

```mermaid
flowchart TB
  UI[Next.js UI] --> API[FastAPI]
  API --> DB[(DB)]
  API --> LLM[Provider adapters]
  API --> MCP[MCP server]
  API --> HITL[Human approvals]
```

See [docs/architecture.md](docs/architecture.md).

## Quick start (local SQLite slice)

```bash
# Backend (use 8010 to avoid CyberShield on :8000)
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload --port 8010

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 (or Compose UI on http://localhost:3010) — demo manager: `manager@eurotrans.example` / password from `.env.example`.

## Docker quick-start

Requires Docker Desktop running. Host ports: API `8010`, UI `3010`, Postgres `5433`, Redis `6380`.

```powershell
.\scripts\start-local.ps1
.\scripts\status-local.ps1
.\scripts\stop-local.ps1
```

Or: `docker compose up --build -d`

## MCP server

```bash
cd mcp-server
pip install -e .
agentsphere-mcp
```

Connection instructions: [mcp-server/README.md](mcp-server/README.md).

## Tests

```bash
cd backend
pytest -q
```

## End-to-end multi-agent demo (target)

1. Sign in as manager.
2. Open **IT Health Supervisor**.
3. Ask for weekly IT health.
4. Observe delegated incident/application tool calls, citations and any approval gates.
5. Reviewer approves controlled write actions in Approval Center.

Status: seeded agents exist; full LangGraph supervisor recording is the next mandatory slice.

## Security

See [SECURITY.md](SECURITY.md). AI may draft actions but cannot independently delete records, send external messages, alter infrastructure or execute arbitrary commands.

## Roadmap & objectives

- [ROADMAP.md](ROADMAP.md)
- [TASKS.md](TASKS.md)
- [docs/objectives.md](docs/objectives.md)

## Screenshots

Actual UI captures (2026-12-08) from the running local stack:

| Screen | File |
|--------|------|
| Login | ![login](docs/screenshots/login.png) |
| Dashboard | ![dashboard](docs/screenshots/dashboard.png) |
| Marketplace | ![marketplace](docs/screenshots/marketplace.png) |
| Agent builder | ![builder](docs/screenshots/agent-builder.png) |
| Workflow editor | ![workflows](docs/screenshots/workflow-editor.png) |
| Conversations | ![conversations](docs/screenshots/conversations.png) |
| Approvals | ![approvals](docs/screenshots/approvals.png) |
| Knowledge | ![knowledge](docs/screenshots/knowledge.png) |

Refresh with Playwright when the UI changes materially (`scripts/capture_screenshots.mjs`).

## Limitations

- Figma designs are not yet verified in Figma.
- Live LLM runs require personal API keys (not included).
- Docker Desktop engine currently unavailable on this machine; Compose/K8s runtime evidence pending.
- Helm/Terraform CLIs not installed locally (`terraform validate` / `helm lint` blocked).
- Cursor live MCP tool-call screenshot still pending after MCP config is added ([docs/mcp-connection.md](docs/mcp-connection.md)).

## License

MIT — see [LICENSE](LICENSE).

## AI-assisted development

This portfolio project is built with Cursor Agent assistance. Commit messages follow Conventional Commits; limitations and mocks are documented rather than disguised.
