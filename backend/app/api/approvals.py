"""Human-in-the-loop approval endpoints with resume and replay protection."""

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.core.security import Role
from app.db.session import get_db
from app.models.agent import ApprovalDecision
from app.models.user import User
from app.services.approval_actions import resume_after_decision
from app.services.audit import record_audit

router = APIRouter(prefix="/approvals", tags=["approvals"])

APPROVAL_TTL_HOURS = 72


class ApprovalOut(BaseModel):
    id: str
    organization_id: str
    run_id: str
    action_type: str
    action_payload: dict
    status: str
    requested_by: str
    decided_by: str | None
    decision_note: str
    created_at: datetime
    decided_at: datetime | None

    model_config = {"from_attributes": True}


class ApprovalDecisionRequest(BaseModel):
    approve: bool
    note: str = Field(default="", max_length=2000)
    expected_payload: dict | None = Field(
        default=None,
        description="Optional payload snapshot; mismatch invalidates authorization",
    )


@router.get("", response_model=list[ApprovalOut])
async def list_approvals(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.REVIEWER)),
) -> list[ApprovalDecision]:
    result = await db.execute(
        select(ApprovalDecision)
        .where(ApprovalDecision.organization_id == user.organization_id)
        .order_by(ApprovalDecision.created_at.desc())
    )
    return list(result.scalars().all())


@router.post("/{approval_id}/decide", response_model=ApprovalOut)
async def decide_approval(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(Role.REVIEWER)),
) -> ApprovalDecision:
    result = await db.execute(
        select(ApprovalDecision).where(
            ApprovalDecision.id == approval_id,
            ApprovalDecision.organization_id == user.organization_id,
        )
    )
    approval = result.scalar_one_or_none()
    if approval is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status != "pending":
        raise HTTPException(status_code=409, detail="Approval already decided")

    age = datetime.now(UTC) - (
        approval.created_at if approval.created_at.tzinfo else approval.created_at.replace(tzinfo=UTC)
    )
    if age > timedelta(hours=APPROVAL_TTL_HOURS):
        approval.status = "expired"
        approval.decided_at = datetime.now(UTC)
        approval.decision_note = "Expired before decision"
        await db.commit()
        raise HTTPException(status_code=410, detail="Approval request expired")

    if approval.requested_by == user.id and user.role != Role.ADMINISTRATOR.value:
        raise HTTPException(
            status_code=403,
            detail="Requester cannot approve their own controlled action",
        )

    approval.status = "approved" if payload.approve else "rejected"
    approval.decided_by = user.id
    approval.decision_note = payload.note
    approval.decided_at = datetime.now(UTC)
    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action=f"approval_{approval.status}",
        resource_type="approval",
        resource_id=approval.id,
        details={"note": payload.note},
    )
    await resume_after_decision(
        db,
        approval=approval,
        actor_id=user.id,
        expected_payload=payload.expected_payload,
    )
    await db.commit()
    await db.refresh(approval)
    return approval
