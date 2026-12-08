# Project audit — AgentSphere AI

Audit date: 2026-12-08 Europe/Brussels  
Auditor: Cursor Auto agent (autonomous portfolio audit)

## Executive summary

Foundation is real (public repo, green CI, auth/RBAC, agent CRUD/run, LangGraph supervisor API, MCP server code). Several employer-demo surfaces are still placeholders. Docker Desktop daemon is down on the host; Helm/Terraform CLIs are missing. **Verified completion: 0/12 objectives fully closed** against strict acceptance criteria; mandatory path is partially implemented.

## Functional findings

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| F-01 | Approvals page is a non-interactive placeholder | Critical | Open → fix this sprint |
| F-02 | Workflows / conversations / knowledge / admin / integrations are placeholders | High | Open |
| F-03 | Mock LLM default; no verified live provider run | High | Blocked on API key |
| F-04 | Supervisor graph uses synthetic findings, not live MCP tool I/O | High | Open |
| F-05 | No RAG retrieval pipeline despite knowledge-base docs | High | Open → implement |
| F-06 | No screenshot evidence in `docs/screenshots/` | High | Open |
| F-07 | Marketplace/dashboard depend on localStorage token; weak empty states | Medium | Partial |
| F-08 | Seeded metrics labeled, but cost monitoring UI thin | Medium | Open |

## Technical findings

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| T-01 | Pytest from repo root fails unless `PYTHONPATH` includes `backend` | Medium | Documented; CI fixed |
| T-02 | React Flow not installed; workflow editor absent | High | Open |
| T-03 | Agent memory flag unused | Medium | Open |
| T-04 | Alembic present; local slice uses SQLAlchemy `create_all` | Medium | Acceptable for dev |
| T-05 | Next.js upgraded to 16.5.1; CI green | Info | Resolved |

## Infrastructure findings

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| I-01 | Docker Desktop engine not running (`dockerDesktopLinuxEngine` missing) | Critical (for OBJ-11) | Blocked |
| I-02 | Helm/Terraform CLIs not installed | High | Blocked for local validate |
| I-03 | K8s only has namespace YAML; no Deployments/Services/probes | High | Open |
| I-04 | Terraform is null_resource placeholder | Medium | Open |
| I-05 | CI builds API/frontend images successfully | Info | Working |

## Security findings

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| S-01 | Approval bypass negative tests incomplete | High | Open → add |
| S-02 | No Dependabot / gitleaks / Trivy in workflows | High | Open → add |
| S-03 | No prompt-injection evaluation suite | Medium | Open |
| S-04 | JWT secret defaults in `.env.example` only (OK) | Info | OK |
| S-05 | MCP tools narrowly scoped (verified by code review) | Info | OK design |

## GitHub findings

| ID | Finding | Severity | Status |
|----|---------|----------|--------|
| G-01 | Public repo ownership/visibility correct | Info | OK |
| G-02 | CI green on main/develop | Info | OK |
| G-03 | Issues + milestone exist; no PRs yet | Medium | Open |
| G-04 | No PR template / Dependabot / branch protection verified | Medium | Open |
| G-05 | Private publisher registered & in window | Info | OK |
| G-06 | Branch protection not confirmed (may need Pro) | Low | Check |

## Verification commands run

```text
pytest (backend PYTHONPATH) → 5 passed
docker ps → daemon unavailable
gh run list → latest CI success
publisher status → allowed=True (Tue evening window)
```

## Priority backlog (execution order)

1. Approvals UI + bypass tests (OBJ-10)
2. RAG service + knowledge API + citations (OBJ-09)
3. MCP automated tests + connection evidence doc (OBJ-08)
4. Minimal React Flow editor (CAP-UI-WF)
5. Security CI (Dependabot, gitleaks, Trivy) (OBJ-01/security)
6. K8s manifests expansion (OBJ-11 prep)
7. Screenshot automation script (OBJ-02/05)
8. Docker Compose when Desktop starts (OBJ-11)
