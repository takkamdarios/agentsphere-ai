# Requirements traceability — AgentSphere AI

Last updated: 2026-12-08 (Europe/Brussels)  
Source of truth: master development prompt (chat), `docs/product-requirements.md`, `docs/objectives.md`, GitHub Issues OBJ-01…12.

## Twelve deadline objectives

| ID | Requirement | Business objective | Priority | Status | Source files | Tests | Evidence | Dependencies | Problems | Acceptance criteria |
|----|-------------|-------------------|----------|--------|--------------|-------|----------|--------------|----------|---------------------|
| OBJ-01 | Public repo, README, CI, publishing automation | Portfolio discoverability & trust | Mandatory | Nearly complete | `.github/workflows/ci.yml`, `README.md`, private publisher | CI green | Public repo + Actions success | GitHub auth | Dry-run matrix incomplete | Public repo; README; CI green; publisher verified |
| OBJ-02 | Professional UI + real Figma | Employer-facing UX | High | Partial | `frontend/src/app/**`, `design/wireframes/**` | lint/build | UI shell builds | Figma account | Figma not verified; placeholders remain | Responsive SaaS UI; verified Figma |
| OBJ-03 | Auth + RBAC negative tests | Access control | High | Partial | `backend/app/core/security.py`, `api/auth.py` | `test_auth_rbac.py` | Negative login/RBAC tests | JWT secret | Coverage thin for reviewer paths | Unauthorized denied; roles enforced |
| OBJ-04 | DB migrations + foundation | Durable app state | Mandatory | Partial | `alembic/`, `models/` | create_all/seed | `/health` + SQLite | DB engine | Postgres path unproven without Docker | Migrations apply; app boots |
| OBJ-05 | Agent create/config/run via UI | Core product loop | Mandatory | Partial | `builder`, `agents/[id]`, `api/agents.py` | API manual | Builder + run timeline | Auth | Screenshots missing | Create/save/execute observable in UI |
| OBJ-06 | Real model provider ≥1 run | Not mock-only AI | Mandatory | Partial | `services/llm.py` | mock only | Adapters present | API key | No live key | One successful non-mock run |
| OBJ-07 | Supervisor + 2 specialists | Multi-agent demo | Mandatory | Partial | `agents/supervisor_graph.py`, `api/orchestration.py` | `test_supervisor_graph.py` | Weekly IT health API | LangGraph | MCP tools not yet invoked live in graph | Recorded supervised workflow |
| OBJ-08 | Genuine MCP + authorized calls | Tool governance | Mandatory | Partial | `mcp-server/**` | pending | Server code + README | MCP SDK | Cursor connection unverified | Tool calls audited & scoped |
| OBJ-09 | RAG + citations | Evidence-based answers | Medium | Incomplete | `knowledge-base/`, planned `services/rag.py` | pending | Synthetic docs only | embeddings | No retrieval pipeline | Citations from ingested docs |
| OBJ-10 | HITL approvals + audit | Safe writes | Mandatory | Partial | `api/approvals.py`, `services/audit.py` | pending | API exists; UI placeholder | RBAC reviewer | UI non-functional; bypass tests thin | Backend gate + UI + audit |
| OBJ-11 | Docker + local Kubernetes | Deployability | Mandatory | Partial | `docker-compose.yml`, `infrastructure/**` | CI image build | Dockerfiles build in CI | Docker Desktop, Helm | Host cluster tooling missing | Compose + K8s running |
| OBJ-12 | Kaggle eval + tests + docs | Evaluation credibility | Medium | Incomplete | `datasets/`, docs | pytest suite | Docs/tests started | Kaggle dataset license | No evaluation run | Metrics + docs + automated tests |

## Additional mandatory capabilities (from master prompt)

| ID | Requirement | Priority | Status | Notes |
|----|-------------|----------|--------|-------|
| CAP-UI-WF | React Flow workflow editor | High | Incomplete | Placeholder page only |
| CAP-MEM | Agent memory | Medium | Incomplete | Flag exists; no persistence layer |
| CAP-COST | Cost/usage monitoring | Medium | Partial | Estimated fields on runs; weak UI |
| CAP-INTEG | CyberShield/DataPulse contracts | Medium | Partial | Docs + MCP mocks; no live HTTP |
| CAP-EVAL | Prompt-injection / security evals | High | Incomplete | Not implemented |
| CAP-FIGMA | Verified Figma designs | Medium | Incomplete | SVG wireframes only |
| CAP-MON | Prometheus/Grafana | Low | Incomplete | Placeholder README |

## Recoverability notes

- Full master prompt was provided in the initiating chat and is **not** stored in the public repo (by design). Requirements above are reconstructed from that prompt plus in-repo docs/issues.
- Private publishing windows and scheduler config live outside Git (`%USERPROFILE%\.agentsphere-portfolio\publishing`).
