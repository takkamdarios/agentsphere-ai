"""Seed demo users and starter agents for EuroTrans Group."""

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import Role, hash_password
from app.db.session import AsyncSessionLocal
from app.models.agent import Agent
from app.models.user import User


async def seed_demo_data() -> None:
    settings = get_settings()
    async with AsyncSessionLocal() as db:
        existing = await db.scalar(
            select(User).where(User.email == settings.demo_admin_email.lower())
        )
        if existing:
            return

        admin = User(
            email=settings.demo_admin_email.lower(),
            full_name="Alex Admin",
            hashed_password=hash_password(settings.demo_admin_password),
            role=Role.ADMINISTRATOR.value,
            organization_id=settings.organization_id,
            department="Platform",
        )
        manager = User(
            email=settings.demo_user_email.lower(),
            full_name="Morgan Manager",
            hashed_password=hash_password(settings.demo_user_password),
            role=Role.CREATOR.value,
            organization_id=settings.organization_id,
            department="IT Operations",
        )
        reviewer = User(
            email="reviewer@eurotrans.example",
            full_name="Riley Reviewer",
            hashed_password=hash_password("ChangeMeReviewer123!"),
            role=Role.REVIEWER.value,
            organization_id=settings.organization_id,
            department="Security",
        )
        db.add_all([admin, manager, reviewer])
        await db.flush()

        supervisor = Agent(
            organization_id=settings.organization_id,
            name="IT Health Supervisor",
            description="Decomposes weekly IT health requests and coordinates specialist agents.",
            icon="radar",
            department="IT Operations",
            owner_id=manager.id,
            instructions=(
                "Decompose the manager request into incident and application tasks. "
                "Delegate, reconcile evidence, and request human approval for write actions."
            ),
            provider="mock",
            model="mock-deterministic",
            allowed_tools=[
                "get_open_incidents",
                "get_application_health",
                "list_applications",
                "search_knowledge_base",
            ],
            approval_required_tools=["propose_record_update"],
            status="published",
            visibility="organization",
        )
        it_support = Agent(
            organization_id=settings.organization_id,
            name="IT Support Specialist",
            description="Classifies incidents and drafts safe troubleshooting summaries.",
            icon="life-buoy",
            department="IT Support",
            owner_id=manager.id,
            instructions="Classify incidents, search knowledge, recommend safe steps, cite sources.",
            provider="mock",
            model="mock-deterministic",
            allowed_tools=["get_open_incidents", "search_knowledge_base"],
            status="published",
        )
        app_owner = Agent(
            organization_id=settings.organization_id,
            name="Application Owner Analyst",
            description="Analyzes inventory, health, licenses and renewal risk.",
            icon="app-window",
            department="Application Ownership",
            owner_id=manager.id,
            instructions=(
                "Analyze application inventory, health and license utilization. "
                "Never expose token values; only expiring token metadata."
            ),
            provider="mock",
            model="mock-deterministic",
            allowed_tools=[
                "list_applications",
                "get_application_health",
                "get_license_utilization",
                "get_expiring_token_metadata",
            ],
            status="published",
        )
        db.add_all([supervisor, it_support, app_owner])
        await db.commit()
