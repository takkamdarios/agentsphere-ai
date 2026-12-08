"""Agent CRUD and execution endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.core.security import Role
from app.db.session import get_db
from app.models.agent import Agent, AgentRun, ApprovalDecision
from app.models.user import User
from app.schemas.agent import (
    AgentCreate,
    AgentOut,
    AgentRunOut,
    AgentRunRequest,
    AgentUpdate,
    DashboardStats,
)
from app.services.audit import record_audit
from app.services.runner import execute_agent_run

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("/stats/dashboard", response_model=DashboardStats)
async def dashboard_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> DashboardStats:
    org = user.organization_id
    agent_count = await db.scalar(
        select(func.count()).select_from(Agent).where(Agent.organization_id == org)
    )
    execution_count = await db.scalar(
        select(func.count()).select_from(AgentRun).where(AgentRun.organization_id == org)
    )
    success_count = await db.scalar(
        select(func.count())
        .select_from(AgentRun)
        .where(AgentRun.organization_id == org, AgentRun.status == "succeeded")
    )
    failure_count = await db.scalar(
        select(func.count())
        .select_from(AgentRun)
        .where(AgentRun.organization_id == org, AgentRun.status == "failed")
    )
    pending_approvals = await db.scalar(
        select(func.count())
        .select_from(ApprovalDecision)
        .where(
            ApprovalDecision.organization_id == org,
            ApprovalDecision.status == "pending",
        )
    )
    avg_duration = await db.scalar(
        select(func.avg(AgentRun.duration_ms)).where(AgentRun.organization_id == org)
    )
    cost = await db.scalar(
        select(func.coalesce(func.sum(AgentRun.estimated_cost_usd), 0.0)).where(
            AgentRun.organization_id == org
        )
    )
    return DashboardStats(
        agent_count=agent_count or 0,
        execution_count=execution_count or 0,
        success_count=success_count or 0,
        failure_count=failure_count or 0,
        pending_approvals=pending_approvals or 0,
        avg_duration_ms=float(avg_duration or 0.0),
        estimated_consumption_usd=float(cost or 0.0),
        seeded=True,
    )


@router.get("", response_model=list[AgentOut])
async def list_agents(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Agent]:
    result = await db.execute(
        select(Agent)
        .where(Agent.organization_id == user.organization_id)
        .order_by(Agent.created_at.desc())
    )
    return list(result.scalars().all())


@router.post("", response_model=AgentOut, status_code=status.HTTP_201_CREATED)
async def create_agent(
    payload: AgentCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> Agent:
    agent = Agent(
        organization_id=user.organization_id,
        owner_id=user.id,
        **payload.model_dump(),
    )
    db.add(agent)
    await db.flush()
    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="agent_created",
        resource_type="agent",
        resource_id=agent.id,
        details={"name": agent.name},
    )
    await db.commit()
    await db.refresh(agent)
    return agent


@router.get("/{agent_id}", response_model=AgentOut)
async def get_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Agent:
    agent = await _get_org_agent(db, user.organization_id, agent_id)
    return agent


@router.patch("/{agent_id}", response_model=AgentOut)
async def update_agent(
    agent_id: str,
    payload: AgentUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> Agent:
    agent = await _get_org_agent(db, user.organization_id, agent_id)
    if agent.owner_id != user.id and user.role != Role.ADMINISTRATOR.value:
        raise HTTPException(status_code=403, detail="Only owner or administrator can update")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(agent, key, value)
    agent.version += 1
    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="agent_updated",
        resource_type="agent",
        resource_id=agent.id,
    )
    await db.commit()
    await db.refresh(agent)
    return agent


@router.post("/{agent_id}/runs", response_model=AgentRunOut, status_code=status.HTTP_201_CREATED)
async def run_agent(
    agent_id: str,
    payload: AgentRunRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AgentRun:
    agent = await _get_org_agent(db, user.organization_id, agent_id)
    run = AgentRun(
        organization_id=user.organization_id,
        agent_id=agent.id,
        requested_by=user.id,
        status="running",
        input_prompt=payload.prompt,
    )
    db.add(run)
    await db.flush()
    return await execute_agent_run(db, agent=agent, run=run)


@router.get("/{agent_id}/runs", response_model=list[AgentRunOut])
async def list_runs(
    agent_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[AgentRun]:
    await _get_org_agent(db, user.organization_id, agent_id)
    result = await db.execute(
        select(AgentRun)
        .where(
            AgentRun.organization_id == user.organization_id,
            AgentRun.agent_id == agent_id,
        )
        .order_by(AgentRun.created_at.desc())
    )
    return list(result.scalars().all())


async def _get_org_agent(db: AsyncSession, organization_id: str, agent_id: str) -> Agent:
    result = await db.execute(
        select(Agent).where(Agent.id == agent_id, Agent.organization_id == organization_id)
    )
    agent = result.scalar_one_or_none()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent
