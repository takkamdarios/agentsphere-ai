"""Multi-agent orchestration endpoints."""

from pathlib import Path
import sys

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.agent import AgentRun
from app.models.user import User
from app.services.audit import record_audit

# Allow importing the portfolio agents package from repo root during local runs.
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


class WeeklyHealthResponse(BaseModel):
    run_id: str
    status: str
    report: str
    events: list[dict]
    sources: list[dict]


@router.post("/weekly-it-health", response_model=WeeklyHealthResponse)
async def weekly_it_health(
    payload: WeeklyHealthRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> WeeklyHealthResponse:
    result = run_weekly_it_health(payload.prompt)
    run = AgentRun(
        organization_id=user.organization_id,
        agent_id="supervisor-graph",
        requested_by=user.id,
        status="succeeded",
        input_prompt=payload.prompt,
        result_summary=result["report"],
        events=result["events"],
        sources=result["sources"],
        estimated_tokens=180,
        estimated_cost_usd=0.0,
        duration_ms=25,
    )
    db.add(run)
    await db.flush()
    await record_audit(
        db,
        organization_id=user.organization_id,
        actor_id=user.id,
        action="supervisor_weekly_it_health",
        resource_type="agent_run",
        resource_id=run.id,
        details={"specialists": ["it_support", "application_owner"]},
    )
    await db.commit()
    await db.refresh(run)
    return WeeklyHealthResponse(
        run_id=run.id,
        status=run.status,
        report=run.result_summary,
        events=run.events,
        sources=run.sources,
    )
