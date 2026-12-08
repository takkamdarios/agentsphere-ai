# Agents

LangGraph orchestration package for Supervisor, IT Support and Application Owner specialists.

- `supervisor_graph.py` — weekly IT health multi-agent graph
- Seeded agent configs also live in `backend/app/db/seed.py`
- HTTP entrypoint: `POST /api/v1/orchestration/weekly-it-health`

```bash
cd backend
$env:PYTHONPATH=".."
pytest tests/test_supervisor_graph.py -q
```
