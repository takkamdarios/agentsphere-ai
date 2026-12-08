"""Multi-agent orchestration endpoints."""

from pathlib import Path
import sys

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.agent import AgentRun, ApprovalDecision
from app.models.user import User
from app.services.audit import record_audit

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agents.supervisor_graph import run_weekly_it_health  # noqa: E402

router = APIRouter(prefix="/orchestration", tags=["orchestration"])


class WeeklyHealthRequest(BaseModel):
    prompt: str = Field(
        default="Prepare the weekly IT health summary for management.",
        min_length=1,
        max_length=4000,
    )
    provider: str | None = Field(
        default=None,
        description="Optional provider override: mock|ollama|grok|openai_compat",
    )
    use_stdio_mcp: bool = Field(
        default=True,
        description="Use genuine MCP stdio protocol (False falls back to in-process for tests)",
    )


class WeeklyHealthResponse(BaseModel):
    run_id: str
    status: str
    report: str
    provider: str
    model: str
    events: list[dict]
    sources: list[dict]
    approval_id: str | None = None


@router.post("/weekly-it-health", response_model=WeeklyHealthResponse)
async def weekly_it_health(
    payload: WeeklyHealthRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> WeeklyHealthResponse:
    settings = get_settings()
    provider_name = payload.provider or settings.llm_provider
    result = await run_weekly_it_health(
        payload.prompt,
        llm_provider_name=provider_name,
        prefer_stdio_mcp=payload.use_stdio_mcp,
    )

    approval_id = None
    status = "succeeded"
    for event in result.get("events", []):
        if event.get("type") == "approval_required":
            status = "awaiting_approval"
            proposal = event.get("proposal") or {}
            approval = ApprovalDecision(
                organization_id=user.organization_id,
                run_id="pending",
                action_type=proposal.get("action_type", "propose_record_update"),
                action_payload=proposal.get("payload") or {},
                status="pending",
                requested_by=user.id,
            )
            db.add(approval)
            await db.flush()
            approval_id = approval.id
            break

    run = AgentRun(
        organization_id=user.organization_id,
        agent_id="supervisor-graph",
        requested_by=user.id,
        status=status,
        input_prompt=payload.prompt,
        result_summary=result.get("report", ""),
        events=result.get("events", []),
        sources=result.get("sources", []),
        estimated_tokens=0,
        estimated_cost_usd=0.0,
        duration_ms=0,
    )
    db.add(run)
    await db.flush()
    if approval_id:
        # Bind approval to the concrete run id.
        from sqlalchemy import select

        approval_row = await db.scalar(
            select(ApprovalDecision).where(ApprovalDecision.id == approval_id)
        )
        if approval_row:
            approval_row.run_id = run.id

    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="supervisor_weekly_it_health",
        resource_type="agent_run",
        resource_id=run.id,
        details={
            "specialists": result.get("plan"),
            "provider": result.get("provider"),
            "model": result.get("model"),
            "approval_id": approval_id,
        },
    )
    await db.commit()
    await db.refresh(run)
    return WeeklyHealthResponse(
        run_id=run.id,
        status=run.status,
        report=run.result_summary,
        provider=str(result.get("provider") or provider_name),
        model=str(result.get("model") or ""),
        events=run.events,
        sources=run.sources,
        approval_id=approval_id,
    )
