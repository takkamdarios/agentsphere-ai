"""Human approval enforcement and bypass resistance."""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import Role, hash_password
from app.db.session import Base, get_db
from app.main import create_app
from app.models.agent import Agent
from app.models.user import User


@pytest.fixture
async def client(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("JWT_SECRET", "ci-test-secret-with-enough-length-32b")
    from app.core.config import get_settings

    get_settings.cache_clear()

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'approve.db'}")
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        user = User(
            email="user@eurotrans.example",
            full_name="User",
            hashed_password=hash_password("ChangeMeUser123!"),
            role=Role.USER.value,
            organization_id="eurotrans-demo",
        )
        reviewer = User(
            email="reviewer@eurotrans.example",
            full_name="Reviewer",
            hashed_password=hash_password("ChangeMeReviewer123!"),
            role=Role.REVIEWER.value,
            organization_id="eurotrans-demo",
        )
        creator = User(
            email="creator@eurotrans.example",
            full_name="Creator",
            hashed_password=hash_password("ChangeMeCreator123!"),
            role=Role.CREATOR.value,
            organization_id="eurotrans-demo",
        )
        session.add_all([user, reviewer, creator])
        await session.flush()
        agent = Agent(
            organization_id="eurotrans-demo",
            name="Write Gate Agent",
            description="Requires approval",
            owner_id=creator.id,
            instructions="Request approval for writes",
            allowed_tools=["propose_record_update"],
            approval_required_tools=["propose_record_update"],
            status="published",
        )
        session.add(agent)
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


@pytest.mark.asyncio
async def test_user_cannot_list_approvals(client: AsyncClient):
    token = await _login(client, "user@eurotrans.example", "ChangeMeUser123!")
    response = await client.get("/api/v1/approvals", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_run_requests_approval_and_user_cannot_decide(client: AsyncClient):
    creator_token = await _login(client, "creator@eurotrans.example", "ChangeMeCreator123!")
    agents = await client.get("/api/v1/agents", headers={"Authorization": f"Bearer {creator_token}"})
    agent_id = agents.json()[0]["id"]
    run = await client.post(
        f"/api/v1/agents/{agent_id}/runs",
        headers={"Authorization": f"Bearer {creator_token}"},
        json={"prompt": "Update the ticket"},
    )
    assert run.status_code == 201
    assert run.json()["status"] == "awaiting_approval"

    user_token = await _login(client, "user@eurotrans.example", "ChangeMeUser123!")
    approvals = await client.get(
        "/api/v1/approvals", headers={"Authorization": f"Bearer {user_token}"}
    )
    assert approvals.status_code == 403

    reviewer_token = await _login(client, "reviewer@eurotrans.example", "ChangeMeReviewer123!")
    listed = await client.get(
        "/api/v1/approvals", headers={"Authorization": f"Bearer {reviewer_token}"}
    )
    assert listed.status_code == 200
    approval_id = listed.json()[0]["id"]

    bypass = await client.post(
        f"/api/v1/approvals/{approval_id}/decide",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"approve": True, "note": "bypass attempt"},
    )
    assert bypass.status_code == 403

    decide = await client.post(
        f"/api/v1/approvals/{approval_id}/decide",
        headers={"Authorization": f"Bearer {reviewer_token}"},
        json={"approve": True, "note": "reviewed"},
    )
    assert decide.status_code == 200
    assert decide.json()["status"] == "approved"
