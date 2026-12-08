"""Execute approved controlled actions exactly once with immutable payload checks."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import AgentRun, ApprovalDecision
from app.models.controlled_action import ControlledActionRecord
from app.services.audit import record_audit


def payload_fingerprint(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


async def resume_after_decision(
    db: AsyncSession,
    *,
    approval: ApprovalDecision,
    actor_id: str,
    expected_payload: dict[str, Any] | None = None,
) -> ApprovalDecision:
    """Resume the waiting run after approve/reject. Approved actions execute once."""
    run = await db.scalar(
        select(AgentRun).where(
            AgentRun.id == approval.run_id,
            AgentRun.organization_id == approval.organization_id,
        )
    )
    if run is None:
        raise HTTPException(status_code=404, detail="Linked agent run not found")

    if approval.status == "rejected":
        events = list(run.events or [])
        events.append(
            {
                "type": "approval_rejected",
                "at": datetime.now(UTC).isoformat(),
                "summary": "Reviewer rejected controlled action; run stopped",
                "approval_id": approval.id,
                "note": approval.decision_note,
            }
        )
        run.events = events
        run.status = "rejected"
        run.completed_at = datetime.now(UTC)
        await record_audit(
            db,
            organization_id=approval.organization_id,
            actor_id=actor_id,
            action="run_rejected_after_approval",
            resource_type="agent_run",
            resource_id=run.id,
            details={"approval_id": approval.id},
        )
        return approval

    if approval.status != "approved":
        raise HTTPException(status_code=409, detail="Approval is not approved")

    current_fp = payload_fingerprint(approval.action_payload or {})
    if expected_payload is not None and payload_fingerprint(expected_payload) != current_fp:
        raise HTTPException(
            status_code=409,
            detail="Approved action payload was modified; authorization invalidated",
        )

    existing = await db.scalar(
        select(ControlledActionRecord).where(ControlledActionRecord.approval_id == approval.id)
    )
    if existing is not None:
        # Idempotent replay protection.
        return approval

    result_body = {
        "record": (approval.action_payload or {}).get("record", "controlled_draft"),
        "summary": (approval.action_payload or {}).get("summary", "Controlled action executed"),
        "executed_at": datetime.now(UTC).isoformat(),
        "action_type": approval.action_type,
    }
    record = ControlledActionRecord(
        organization_id=approval.organization_id,
        approval_id=approval.id,
        run_id=approval.run_id,
        action_type=approval.action_type,
        action_payload=dict(approval.action_payload or {}),
        payload_hash=current_fp,
        result=result_body,
        executed_by=actor_id,
    )
    db.add(record)
    await db.flush()

    events = list(run.events or [])
    events.append(
        {
            "type": "approval_approved",
            "at": datetime.now(UTC).isoformat(),
            "summary": "Reviewer approved controlled action",
            "approval_id": approval.id,
            "note": approval.decision_note,
        }
    )
    events.append(
        {
            "type": "controlled_action_executed",
            "at": datetime.now(UTC).isoformat(),
            "summary": f"Executed approved action '{approval.action_type}' once",
            "approval_id": approval.id,
            "result": result_body,
            "payload_hash": current_fp,
        }
    )
    run.events = events
    run.status = "succeeded"
    run.completed_at = datetime.now(UTC)
    if result_body.get("summary"):
        run.result_summary = (run.result_summary or "") + (
            f"\n\nApproved action executed: {result_body['summary']}"
        )

    await record_audit(
        db,
        organization_id=approval.organization_id,
        actor_id=actor_id,
        action="controlled_action_executed",
        resource_type="controlled_action",
        resource_id=record.id,
        details={
            "approval_id": approval.id,
            "run_id": run.id,
            "payload_hash": current_fp,
        },
    )
    return approval
