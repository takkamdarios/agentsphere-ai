# Architecture

## Overview

AgentSphere AI is a modular enterprise agent platform:

- **frontend/** — Next.js + React + Tailwind UI (builder, marketplace, runs, approvals)
- **backend/** — FastAPI API, auth/RBAC, orchestration entrypoints, audit trail
- **agents/** — LangGraph graphs and specialist agent definitions (expanding)
- **mcp-server/** — Custom MCP server with narrowly scoped tools
- **knowledge-base/** — Synthetic docs and RAG assets
- **infrastructure/** — Terraform, Kubernetes manifests, Helm chart
- **monitoring/** — Prometheus/Grafana assets

```mermaid
flowchart LR
  User[Operator] --> UI[Next.js UI]
  UI --> API[FastAPI]
  API --> DB[(PostgreSQL / SQLite)]
  API --> Redis[(Redis)]
  API --> LLM[Provider adapters]
  API --> MCP[AgentSphere MCP]
  MCP --> Fixtures[Synthetic enterprise data]
  API --> Approvals[Human approval gate]
  Approvals --> Audit[Audit events]
```

## Runtime model providers

Configurable via `LLM_PROVIDER`:

| Provider | Adapter | Notes |
|----------|---------|-------|
| `mock` | Deterministic | Offline tests / default |
| `grok` / `xai` | OpenAI-compatible | Requires personal API key |
| `openai_compat` | OpenAI-compatible | Custom base URL |
| `ollama` | Local HTTP | No cloud credits |

Cursor/Grok subscription does **not** imply application runtime credits.

## Security boundaries

- Workspace isolation by `organization_id`
- Role checks on mutating endpoints
- Approval-required tools cannot execute side effects without reviewer decision
- MCP excludes shell/SQL/credential tools
