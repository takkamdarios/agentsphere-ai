"""Workflow validation/execution and approval resume coverage."""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import Role, hash_password
from app.db.session import Base, get_db
from app.main import create_app
from app.models.user import User
from app.services.workflow_engine import validate_workflow


@pytest.fixture
async def client(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("JWT_SECRET", "ci-test-secret-with-enough-length-32b")
    monkeypatch.setenv("LLM_PROVIDER", "mock")
    from app.core.config import get_settings

    get_settings.cache_clear()

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'wf.db'}")
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        creator = User(
            email="creator@eurotrans.example",
            full_name="Creator",
            hashed_password=hash_password("ChangeMeCreator123!"),
            role=Role.CREATOR.value,
            organization_id="eurotrans-demo",
        )
        reviewer = User(
            email="reviewer@eurotrans.example",
            full_name="Reviewer",
            hashed_password=hash_password("ChangeMeReviewer123!"),
            role=Role.REVIEWER.value,
            organization_id="eurotrans-demo",
        )
        session.add_all([creator, reviewer])
        await session.commit()

    app = create_app()

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    await engine.dispose()
    get_settings.cache_clear()


async def _login(client: AsyncClient, email: str, password: str) -> str:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_validate_rejects_cycle():
    nodes = [
        {"id": "a", "data": {"label": "Start"}, "type": "input"},
        {"id": "b", "data": {"label": "End"}, "type": "output"},
    ]
    edges = [{"source": "a", "target": "b"}, {"source": "b", "target": "a"}]
    errors = validate_workflow(nodes, edges)
    assert any("cycle" in e.lower() for e in errors)


@pytest.mark.asyncio
async def test_workflow_mcp_execute_and_approval_resume(client: AsyncClient):
    token = await _login(client, "creator@eurotrans.example", "ChangeMeCreator123!")
    nodes = [
        {"id": "start", "data": {"label": "Start"}, "type": "input"},
        {"id": "mcp", "data": {"label": "MCP tools", "tool": "list_applications"}},
        {"id": "approval", "data": {"label": "Human approval"}},
        {"id": "report", "data": {"label": "Report"}},
        {"id": "end", "data": {"label": "End"}, "type": "output"},
    ]
    edges = [
        {"source": "start", "target": "mcp"},
        {"source": "mcp", "target": "approval"},
        {"source": "approval", "target": "report"},
        {"source": "report", "target": "end"},
    ]
    created = await client.post(
        "/api/v1/workflows",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "MCP approval path",
            "description": "Executable visual workflow",
            "nodes": nodes,
            "edges": edges,
            "status": "published",
        },
    )
    assert created.status_code == 201, created.text
    workflow_id = created.json()["id"]

    executed = await client.post(
        f"/api/v1/workflows/{workflow_id}/execute",
        headers={"Authorization": f"Bearer {token}"},
        json={"prompt": "List applications and request approval", "use_stdio_mcp": False},
    )
    assert executed.status_code == 200, executed.text
    body = executed.json()
    assert body["status"] == "awaiting_approval"
    assert body["approval_id"]
    assert any(e.get("type") == "mcp_tool_call" for e in body["events"])

    reviewer = await _login(client, "reviewer@eurotrans.example", "ChangeMeReviewer123!")
    decided = await client.post(
        f"/api/v1/approvals/{body['approval_id']}/decide",
        headers={"Authorization": f"Bearer {reviewer}"},
        json={"approve": True, "note": "Looks good"},
    )
    assert decided.status_code == 200, decided.text
    assert decided.json()["status"] == "approved"

    # Replay decide must conflict.
    replay = await client.post(
        f"/api/v1/approvals/{body['approval_id']}/decide",
        headers={"Authorization": f"Bearer {reviewer}"},
        json={"approve": True, "note": "again"},
    )
    assert replay.status_code == 409


@pytest.mark.asyncio
async def test_conversation_isolation(client: AsyncClient):
    creator = await _login(client, "creator@eurotrans.example", "ChangeMeCreator123!")
    reviewer = await _login(client, "reviewer@eurotrans.example", "ChangeMeReviewer123!")
    created = await client.post(
        "/api/v1/conversations",
        headers={"Authorization": f"Bearer {creator}"},
        json={"title": "Private thread"},
    )
    assert created.status_code == 201
    conversation_id = created.json()["id"]
    msg = await client.post(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers={"Authorization": f"Bearer {creator}"},
        json={"role": "user", "content": "Keep this private"},
    )
    assert msg.status_code == 201
    other = await client.get(
        f"/api/v1/conversations/{conversation_id}/messages",
        headers={"Authorization": f"Bearer {reviewer}"},
    )
    assert other.status_code == 404
