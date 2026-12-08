# AgentSphere AI

Enterprise agent creation, orchestration and automation platform for a Belgian job-search portfolio.

**Repository:** https://github.com/takkamdarios/agentsphere-ai  
**Organization scenario:** EuroTrans Group (fictional European enterprise)

![AgentSphere visual identity](design/wireframes/brand-mark.svg)

## Business problem

Staff waste time switching tools, searching documentation, reviewing incidents, licenses, project status and security alerts, then assembling repetitive reports. AgentSphere centralizes creation, sharing, execution and monitoring of governed AI agents.

## Target users

Application Owners, IT support engineers, project managers, business analysts, HR, security analysts, data analysts, department managers, AI developers and platform administrators.

## Features (current foundation)

- Sign-in with JWT authentication and RBAC (`user`, `creator`, `reviewer`, `administrator`)
- Agent marketplace, builder and execution timeline
- Deterministic mock LLM provider plus Grok / OpenAI-compatible / Ollama adapters
- Custom MCP server with narrowly scoped enterprise tools
- Backend-enforced approval records and audit events
- Docker Compose stack and Kubernetes/Helm scaffolds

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
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 — demo manager: `manager@eurotrans.example` / password from `.env.example`.

## Docker quick-start

Requires Docker Desktop running:

```bash
docker compose up --build
```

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

## Limitations

- Figma designs are not yet verified in Figma.
- Live LLM runs require personal API keys (not included).
- Kubernetes/Helm/Terraform evidence pending host tooling and Docker Desktop.
- Screenshots will be captured from a running stack and linked under `docs/screenshots/`.

## License

MIT — see [LICENSE](LICENSE).

## AI-assisted development

This portfolio project is built with Cursor Agent assistance. Commit messages follow Conventional Commits; limitations and mocks are documented rather than disguised.
