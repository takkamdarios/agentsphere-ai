# Learning note — Foundation day (2026-12-08)

## Technologies touched

| Technology | What it does | Where it appears |
|------------|--------------|------------------|
| Next.js App Router | React UI with file-based routes | `frontend/src/app` |
| FastAPI | Async Python HTTP API | `backend/app/main.py` |
| SQLAlchemy + Alembic | ORM and migrations | `backend/app/models`, `backend/alembic` |
| JWT + RBAC | Stateless auth and role gates | `backend/app/core/security.py`, `deps.py` |
| MCP | Tool protocol for agents/IDEs | `mcp-server/src/agentsphere_mcp` |
| Docker Compose | Local multi-service runtime | `docker-compose.yml` |

## How components communicate

Browser → Next.js pages → `NEXT_PUBLIC_API_URL` → FastAPI → DB / LLM adapters / MCP tools. Approvals are persisted before write-like tools can proceed.

## How to test

```bash
cd backend && pytest -q
curl http://localhost:8000/health
```

## Interview angles

- Why mock LLM providers for CI?
- How do you prevent approval bypass?
- What belongs in an MCP tool vs an unrestricted plugin?

## Small exercise

Add a Playwright test that signs in and asserts the dashboard heading renders when the API is available.
