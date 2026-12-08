"""Persisted visual workflow CRUD, validation and execution."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_role
from app.core.security import Role
from app.db.session import get_db
from app.models.agent import AgentRun, ApprovalDecision
from app.models.user import User
from app.models.workflow import WorkflowDefinition, WorkflowRun
from app.services.audit import record_audit
from app.services.workflow_engine import execute_workflow_definition, validate_workflow

router = APIRouter(prefix="/workflows", tags=["workflows"])


class WorkflowUpsert(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str = ""
    nodes: list[dict] = Field(default_factory=list)
    edges: list[dict] = Field(default_factory=list)
    status: str = "draft"


class WorkflowOut(BaseModel):
    id: str
    organization_id: str
    owner_id: str
    name: str
    description: str
    version: int
    nodes: list
    edges: list
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class WorkflowExecuteRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    use_stdio_mcp: bool = True


class WorkflowExecuteResponse(BaseModel):
    workflow_run_id: str
    status: str
    result_summary: str
    events: list[dict]
    approval_id: str | None = None


@router.get("", response_model=list[WorkflowOut])
async def list_workflows(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[WorkflowDefinition]:
    result = await db.execute(
        select(WorkflowDefinition)
        .where(WorkflowDefinition.organization_id == user.organization_id)
        .order_by(WorkflowDefinition.updated_at.desc())
    )
    return list(result.scalars().all())


@router.post("", response_model=WorkflowOut, status_code=201)
async def create_workflow(
    payload: WorkflowUpsert,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> WorkflowDefinition:
    errors = validate_workflow(payload.nodes, payload.edges)
    if errors and payload.status == "published":
        raise HTTPException(status_code=400, detail={"validation_errors": errors})
    row = WorkflowDefinition(
        organization_id=user.organization_id,
        owner_id=user.id,
        name=payload.name,
        description=payload.description,
        nodes=payload.nodes,
        edges=payload.edges,
        status=payload.status,
    )
    db.add(row)
    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="workflow_created",
        resource_type="workflow",
        resource_id=None,
        details={"name": payload.name},
    )
    await db.commit()
    await db.refresh(row)
    return row


@router.put("/{workflow_id}", response_model=WorkflowOut)
async def update_workflow(
    workflow_id: str,
    payload: WorkflowUpsert,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> WorkflowDefinition:
    row = await db.scalar(
        select(WorkflowDefinition).where(
            WorkflowDefinition.id == workflow_id,
            WorkflowDefinition.organization_id == user.organization_id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if row.owner_id != user.id and user.role != Role.ADMINISTRATOR.value:
        raise HTTPException(status_code=403, detail="Not workflow owner")
    errors = validate_workflow(payload.nodes, payload.edges)
    if errors and payload.status == "published":
        raise HTTPException(status_code=400, detail={"validation_errors": errors})
    row.name = payload.name
    row.description = payload.description
    row.nodes = payload.nodes
    row.edges = payload.edges
    row.status = payload.status
    row.version += 1
    await db.commit()
    await db.refresh(row)
    return row


@router.post("/{workflow_id}/validate")
async def validate_saved_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    row = await db.scalar(
        select(WorkflowDefinition).where(
            WorkflowDefinition.id == workflow_id,
            WorkflowDefinition.organization_id == user.organization_id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    errors = validate_workflow(row.nodes or [], row.edges or [])
    return {"valid": not errors, "errors": errors}


@router.post("/{workflow_id}/execute", response_model=WorkflowExecuteResponse)
async def execute_workflow(
    workflow_id: str,
    payload: WorkflowExecuteRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.CREATOR)),
) -> WorkflowExecuteResponse:
    row = await db.scalar(
        select(WorkflowDefinition).where(
            WorkflowDefinition.id == workflow_id,
            WorkflowDefinition.organization_id == user.organization_id,
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    errors = validate_workflow(row.nodes or [], row.edges or [])
    if errors:
        raise HTTPException(status_code=400, detail={"validation_errors": errors})

    try:
        result = await execute_workflow_definition(
            nodes=row.nodes or [],
            edges=row.edges or [],
            prompt=payload.prompt,
            prefer_stdio_mcp=payload.use_stdio_mcp,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    wf_run = WorkflowRun(
        organization_id=user.organization_id,
        workflow_id=row.id,
        requested_by=user.id,
        status=result["status"],
        input_prompt=payload.prompt,
        result_summary=result["result_summary"],
        events=result["events"],
        completed_at=datetime.now(UTC) if result["status"] != "awaiting_approval" else None,
    )
    db.add(wf_run)
    await db.flush()

    approval_id = None
    if result["status"] == "awaiting_approval":
        proposal = result.get("proposal") or {}
        agent_run = AgentRun(
            organization_id=user.organization_id,
            agent_id=row.id,
            requested_by=user.id,
            status="awaiting_approval",
            input_prompt=payload.prompt,
            result_summary=result["result_summary"],
            events=result["events"],
        )
        db.add(agent_run)
        await db.flush()
        approval = ApprovalDecision(
            organization_id=user.organization_id,
            run_id=agent_run.id,
            action_type=proposal.get("action_type", "propose_record_update"),
            action_payload=proposal.get("payload") or {},
            status="pending",
            requested_by=user.id,
        )
        db.add(approval)
        await db.flush()
        approval_id = approval.id

    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="workflow_executed",
        resource_type="workflow_run",
        resource_id=wf_run.id,
        details={"workflow_id": row.id, "status": wf_run.status, "approval_id": approval_id},
    )
    await db.commit()
    await db.refresh(wf_run)
    return WorkflowExecuteResponse(
        workflow_run_id=wf_run.id,
        status=wf_run.status,
        result_summary=wf_run.result_summary,
        events=wf_run.events,
        approval_id=approval_id,
    )
