"""Authentication and RBAC negative/positive tests."""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import Role, hash_password
from app.db.session import Base, get_db
from app.main import create_app
from app.models.user import User


@pytest.fixture
async def client(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("JWT_SECRET", "ci-test-secret-with-enough-length-32b")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")

    from app.core.config import get_settings

    get_settings.cache_clear()

    db_path = tmp_path / "test.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}")
    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        session.add_all(
            [
                User(
                    email="admin@eurotrans.example",
                    full_name="Admin",
                    hashed_password=hash_password("ChangeMeAdmin123!"),
                    role=Role.ADMINISTRATOR.value,
                    organization_id="eurotrans-demo",
                ),
                User(
                    email="user@eurotrans.example",
                    full_name="User",
                    hashed_password=hash_password("ChangeMeUser123!"),
                    role=Role.USER.value,
                    organization_id="eurotrans-demo",
                ),
            ]
        )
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


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@eurotrans.example", "password": "ChangeMeAdmin123!"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_login_failure(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@eurotrans.example", "password": "wrong-password"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_agent_requires_creator_role(client: AsyncClient):
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "user@eurotrans.example", "password": "ChangeMeUser123!"},
    )
    token = login.json()["access_token"]
    response = await client.post(
        "/api/v1/agents",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Should Fail", "description": "user cannot create"},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_unauthorized_without_token(client: AsyncClient):
    response = await client.get("/api/v1/agents")
    assert response.status_code == 401
