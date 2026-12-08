"""Bounded agent execution with observable events (no hidden CoT)."""

from __future__ import annotations

import time
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent, AgentRun, ApprovalDecision
from app.services.audit import record_audit
from app.services.llm import get_llm_provider
from app.services.rag import retrieve


WRITE_TOOLS = {
    "draft_external_message",
    "propose_record_update",
    "request_license_renewal",
}


async def execute_agent_run(
    db: AsyncSession,
    *,
    agent: Agent,
    run: AgentRun,
) -> AgentRun:
    started = time.perf_counter()
    events: list[dict[str, Any]] = [
        {
            "type": "run_started",
            "at": datetime.now(UTC).isoformat(),
            "summary": f"Started agent '{agent.name}'",
        }
    ]
    sources: list[dict[str, Any]] = []

    try:
        provider = get_llm_provider(override=agent.provider)
        system = (
            f"You are {agent.name}. Follow instructions and cite sources. "
            f"Instructions:\n{agent.instructions}"
        )
        events.append(
            {
                "type": "provider_selected",
                "at": datetime.now(UTC).isoformat(),
                "summary": f"Using provider={agent.provider} model={agent.model}",
            }
        )

        # Simulated tool reads for the first vertical slice / demo path.
        for tool in agent.allowed_tools[:5]:
            if tool in WRITE_TOOLS or tool in (agent.approval_required_tools or []):
                approval = ApprovalDecision(
                    organization_id=run.organization_id,
                    run_id=run.id,
                    action_type=tool,
                    action_payload={"reason": "Controlled write requires human approval"},
                    status="pending",
                    requested_by=run.requested_by,
                )
                db.add(approval)
                await db.flush()
                events.append(
                    {
                        "type": "approval_requested",
                        "at": datetime.now(UTC).isoformat(),
                        "summary": f"Human approval required for tool '{tool}'",
                        "approval_id": approval.id,
                    }
                )
                run.status = "awaiting_approval"
                run.events = events
                run.sources = sources
                run.duration_ms = int((time.perf_counter() - started) * 1000)
                await record_audit(
                    db,
                    organization_id=run.organization_id,
                    actor_id=run.requested_by,
                    action="approval_requested",
                    resource_type="agent_run",
                    resource_id=run.id,
                    details={"tool": tool},
                )
                await db.commit()
                await db.refresh(run)
                return run

            events.append(
                {
                    "type": "tool_call",
                    "at": datetime.now(UTC).isoformat(),
                    "summary": f"Called tool '{tool}' (authorized scope)",
                    "tool": tool,
                }
            )
            sources.append(
                {
                    "tool": tool,
                    "label": f"Synthetic fixture from {tool}",
                    "citation": f"mcp://agentsphere/{tool}",
                }
            )

        citations = retrieve(run.input_prompt, limit=3)
        for citation in citations:
            sources.append(
                {
                    "tool": "rag_retrieve",
                    "label": citation.title,
                    "citation": citation.as_dict()["citation"],
                    "excerpt": citation.excerpt,
                    "path": citation.path,
                    "score": citation.score,
                }
            )
        events.append(
            {
                "type": "rag_retrieved",
                "at": datetime.now(UTC).isoformat(),
                "summary": f"Retrieved {len(citations)} knowledge citations",
            }
        )

        grounded = (
            f"{run.input_prompt}\n\nCite these sources:\n"
            + "\n".join(f"- {c.title}: {c.excerpt}" for c in citations)
        )
        result = await provider.complete(grounded, system=system, model=agent.model)
        events.append(
            {
                "type": "model_completed",
                "at": datetime.now(UTC).isoformat(),
                "summary": "Model returned observable summary (no hidden reasoning)",
                "provider": result.provider,
                "model": result.model,
            }
        )
        run.status = "succeeded"
        run.result_summary = result.content
        run.estimated_tokens = result.total_tokens
        run.estimated_cost_usd = float(result.estimated_cost_usd or 0.0)
        events.append(
            {
                "type": "usage",
                "at": datetime.now(UTC).isoformat(),
                "summary": "Provider usage recorded",
                "usage": result.usage_dict(),
            }
        )
        run.completed_at = datetime.now(UTC)
    except Exception as exc:  # noqa: BLE001 — surface failure into run record
        run.status = "failed"
        run.error = str(exc)
        events.append(
            {
                "type": "run_failed",
                "at": datetime.now(UTC).isoformat(),
                "summary": "Execution failed",
                "error": str(exc),
            }
        )
        run.completed_at = datetime.now(UTC)

    run.events = events
    run.sources = sources
    run.duration_ms = int((time.perf_counter() - started) * 1000)
    await record_audit(
        db,
        organization_id=run.organization_id,
        actor_id=run.requested_by,
        action=f"run_{run.status}",
        resource_type="agent_run",
        resource_id=run.id,
        details={"status": run.status, "duration_ms": run.duration_ms},
    )
    await db.commit()
    await db.refresh(run)
    return run
