"""Audit trail helpers."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import AuditEvent


async def record_audit(
    db: AsyncSession,
    *,
    organization_id: str,
    actor_id: str | None,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    details: dict | None = None,
) -> AuditEvent:
    event = AuditEvent(
        organization_id=organization_id,
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details or {},
    )
    db.add(event)
    await db.flush()
    return event
