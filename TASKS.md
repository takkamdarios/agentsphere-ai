# TASKS — AgentSphere AI

Last updated: 2026-12-08 20:50 Europe/Brussels

## Next executable task

1. Complete agent builder versioning / duplicate / archive + UI execution path polish.
2. Kaggle dataset acquisition + baseline vs agent evaluation.
3. Install Helm CLI (optional) and finish chart install path; capture K8s screenshots.
4. Figma authentication/import when credentials available.
5. Publish queued commits during Brussels window via publishing controller / PR lifecycle.

## Completed this corrective sprint

- Removed hardcoded supervisor findings; specialists call MCP tools + LLM.
- Dynamic specialist routing from request text.
- Genuine MCP stdio client; Docker live `mcp-stdio` tool calls evidenced.
- Mutable enterprise store; changing incidents/licenses changes analysis.
- RAG no longer returns unrelated zero-score docs; local embeddings + document API.
- Pricing registry; Ollama live non-mock completion evidenced in Docker orchestration.
- Compose stack verified: API 8010, UI 3010, Postgres 5433, Redis 6380 + pgvector.
- Approval resume executes controlled action once with replay protection.
- React Flow workflows persist and execute via backend (MCP + approval nodes).
- Persistent conversations with owner isolation.
- kind namespace `agentsphere` deployed; API `/health` via port-forward.
- Terraform Azure reference modules validate successfully.

## Blockers requiring user intervention

- Figma authentication/import.
- Confirm Cursor reload to pick up `.cursor/mcp.json` for live MCP tool calls from Cursor.
- Optional: Helm CLI install if chart-based deploy is required for demos.
