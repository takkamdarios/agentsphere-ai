"""AgentSphere AI FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api import agents, approvals, auth, conversations, knowledge, orchestration, workflows
from app.core.config import get_settings
from app.db.seed import seed_demo_data
from app.db.session import Base, engine
from app.models import (  # noqa: F401 — register metadata
    Agent,
    AgentRun,
    ApprovalDecision,
    AuditEvent,
    ControlledActionRecord,
    Conversation,
    ConversationMessage,
    KnowledgeChunk,
    KnowledgeDocument,
    User,
    WorkflowDefinition,
    WorkflowRun,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    # Development convenience: create tables when migrations are not yet applied.
    if settings.app_env == "development":
        async with engine.begin() as conn:
            if settings.database_url.startswith("postgresql"):
                await conn.exec_driver_sql("CREATE EXTENSION IF NOT EXISTS vector")
            await conn.run_sync(Base.metadata.create_all)
        await seed_demo_data()
    elif settings.app_env == "test":
        # Tests manage their own schema and fixtures.
        pass
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=__version__,
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.app_url, "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(auth.router, prefix="/api/v1")
    application.include_router(agents.router, prefix="/api/v1")
    application.include_router(approvals.router, prefix="/api/v1")
    application.include_router(knowledge.router, prefix="/api/v1")
    application.include_router(orchestration.router, prefix="/api/v1")
    application.include_router(workflows.router, prefix="/api/v1")
    application.include_router(conversations.router, prefix="/api/v1")

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": settings.app_name, "version": __version__}

    return application


app = create_app()
