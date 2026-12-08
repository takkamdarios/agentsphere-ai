"""Human-in-the-loop approval endpoints."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_role
from app.core.security import Role
from app.db.session import get_db
from app.models.agent import ApprovalDecision
from app.models.user import User
from app.services.audit import record_audit

router = APIRouter(prefix="/approvals", tags=["approvals"])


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
    await db.commit()
    await db.refresh(approval)
    return approval
