# Testing

## Backend

```bash
cd backend
pytest -q
```

Coverage focus: authentication failures, RBAC denials, agent create/run happy path, approval enforcement.

## Frontend

```bash
cd frontend
npm run lint
npm run build
```

Playwright journeys will live under `tests/e2e/` once the stack is verified running.
