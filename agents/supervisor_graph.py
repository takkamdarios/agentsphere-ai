"""LangGraph supervisor that plans specialists and executes real MCP tools + LLM analysis."""

from __future__ import annotations

import json
import re
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, StateGraph

from app.services.llm import get_llm_provider
from app.services.mcp_client import InProcessMcpClient, McpClient, get_mcp_client
from app.services.rag import retrieve


def _append(left: list[dict[str, Any]] | None, right: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    return (left or []) + (right or [])


class HealthState(TypedDict, total=False):
    request: str
    plan: list[str]
    incident_findings: str
    application_findings: str
    security_findings: str
    metrics_findings: str
    report: str
    provider: str
    model: str
    events: Annotated[list[dict[str, Any]], _append]
    sources: Annotated[list[dict[str, Any]], _append]
    mcp_client: McpClient
    llm_provider_name: str


def _detect_specialists(request: str) -> list[str]:
    text = request.lower()
    selected: list[str] = []
    if any(k in text for k in ("incident", "ticket", "outage", "support", "triage", "health", "weekly")):
        selected.append("it_support")
    if any(
        k in text
        for k in ("application", "license", "renewal", "token", "inventory", "owner", "health", "weekly")
    ):
        selected.append("application_owner")
    if any(k in text for k in ("security", "alert", "risk", "cyber", "vpn", "nis2")):
        selected.append("cybersecurity")
    if any(k in text for k in ("metric", "cost", "kpi", "trend", "datapulse", "analytics")):
        selected.append("data_analyst")
    if not selected:
        selected = ["it_support", "application_owner"]
    seen: set[str] = set()
    ordered: list[str] = []
    for item in selected:
        if item not in seen:
            ordered.append(item)
            seen.add(item)
    return ordered


async def supervisor_plan(state: HealthState) -> dict[str, Any]:
    plan = _detect_specialists(state["request"])
    return {
        "plan": plan,
        "events": [
            {
                "type": "supervisor_plan",
                "summary": f"Execution plan specialists={','.join(plan)}",
                "plan": plan,
            }
        ],
    }


def route_after_plan(state: HealthState) -> str:
    plan = state.get("plan") or []
    if "it_support" in plan:
        return "it_support"
    if "application_owner" in plan:
        return "application_owner"
    if "cybersecurity" in plan:
        return "cybersecurity"
    if "data_analyst" in plan:
        return "data_analyst"
    return "supervisor_reconcile"


async def it_support_agent(state: HealthState) -> dict[str, Any]:
    client = state.get("mcp_client") or InProcessMcpClient()
    incidents = await client.call_tool("get_open_incidents")
    kb = await client.call_tool("search_knowledge_base", {"query": "incident triage ERP performance"})
    citations = retrieve(state["request"], limit=2, min_score=0.15)
    provider = get_llm_provider(override=state.get("llm_provider_name") or "mock")
    analysis = await provider.complete(
        (
            f"User request: {state['request']}\n"
            f"Open incidents JSON: {json.dumps(incidents.content)}\n"
            f"Knowledge JSON: {json.dumps(kb.content)}\n"
            "Summarize open incidents, severity, and safe next troubleshooting steps. "
            "Cite only provided evidence. Do not invent IDs."
        ),
        system="You are the EuroTrans IT Support specialist agent. Be concise and evidence-based.",
    )
    sources = [incidents.citation(), kb.citation()] + [c.as_dict() for c in citations]
    return {
        "incident_findings": analysis.content,
        "provider": analysis.provider,
        "model": analysis.model,
        "events": [
            {
                "type": "mcp_tool_call",
                "summary": f"IT Support called {incidents.tool} via {incidents.protocol}",
                "invocation_id": incidents.invocation_id,
            },
            {
                "type": "mcp_tool_call",
                "summary": f"IT Support called {kb.tool} via {kb.protocol}",
                "invocation_id": kb.invocation_id,
            },
            {
                "type": "model_completed",
                "summary": "IT Support model analysis completed",
                "provider": analysis.provider,
                "model": analysis.model,
                "usage": analysis.usage_dict(),
            },
            {"type": "it_support_complete", "summary": "Incident analysis complete"},
        ],
        "sources": sources,
    }


async def application_owner_agent(state: HealthState) -> dict[str, Any]:
    client = state.get("mcp_client") or InProcessMcpClient()
    apps = await client.call_tool("list_applications")
    sources = [apps.citation()]
    events: list[dict[str, Any]] = [
        {
            "type": "mcp_tool_call",
            "summary": f"Application Owner called {apps.tool} via {apps.protocol}",
            "invocation_id": apps.invocation_id,
        }
    ]
    details: list[dict[str, Any]] = []
    for app in apps.content.get("applications", []):
        app_id = app["application_id"]
        health = await client.call_tool("get_application_health", {"application_id": app_id})
        license_info = await client.call_tool(
            "get_license_utilization", {"application_id": app_id}
        )
        sources.extend([health.citation(), license_info.citation()])
        events.extend(
            [
                {
                    "type": "mcp_tool_call",
                    "summary": f"Called get_application_health for {app_id}",
                    "invocation_id": health.invocation_id,
                },
                {
                    "type": "mcp_tool_call",
                    "summary": f"Called get_license_utilization for {app_id}",
                    "invocation_id": license_info.invocation_id,
                },
            ]
        )
        details.append({"application": app, "health": health.content, "license": license_info.content})

    tokens = await client.call_tool("get_expiring_token_metadata", {"days": 30})
    sources.append(tokens.citation())
    events.append(
        {
            "type": "mcp_tool_call",
            "summary": "Called get_expiring_token_metadata",
            "invocation_id": tokens.invocation_id,
        }
    )
    provider = get_llm_provider(override=state.get("llm_provider_name") or "mock")
    analysis = await provider.complete(
        (
            f"User request: {state['request']}\n"
            f"Application details JSON: {json.dumps(details)}\n"
            f"Expiring token metadata JSON: {json.dumps(tokens.content)}\n"
            "Produce an application-owner summary covering health, license risk (>85%), "
            "and expiring token metadata (never invent token values)."
        ),
        system="You are the EuroTrans Application Owner analyst. Be concise and evidence-based.",
    )
    events.append(
        {
            "type": "model_completed",
            "summary": "Application Owner model analysis completed",
            "provider": analysis.provider,
            "model": analysis.model,
            "usage": analysis.usage_dict(),
        }
    )
    events.append({"type": "application_owner_complete", "summary": "Application analysis complete"})
    return {
        "application_findings": analysis.content,
        "provider": analysis.provider,
        "model": analysis.model,
        "events": events,
        "sources": sources,
    }


async def cybersecurity_agent(state: HealthState) -> dict[str, Any]:
    client = state.get("mcp_client") or InProcessMcpClient()
    alerts = await client.call_tool("get_security_alerts")
    provider = get_llm_provider(override=state.get("llm_provider_name") or "mock")
    analysis = await provider.complete(
        (
            f"User request: {state['request']}\n"
            f"Security alerts JSON: {json.dumps(alerts.content)}\n"
            "Summarize risks and defensive recommendations. Do not invent alerts."
        ),
        system="You are the EuroTrans Cybersecurity specialist.",
    )
    return {
        "security_findings": analysis.content,
        "provider": analysis.provider,
        "model": analysis.model,
        "events": [
            {
                "type": "mcp_tool_call",
                "summary": f"Cybersecurity called {alerts.tool}",
                "invocation_id": alerts.invocation_id,
            },
            {"type": "cybersecurity_complete", "summary": "Security analysis complete"},
        ],
        "sources": [alerts.citation()],
    }


async def data_analyst_agent(state: HealthState) -> dict[str, Any]:
    client = state.get("mcp_client") or InProcessMcpClient()
    metrics = await client.call_tool("get_approved_business_metrics")
    provider = get_llm_provider(override=state.get("llm_provider_name") or "mock")
    analysis = await provider.complete(
        (
            f"User request: {state['request']}\n"
            f"Approved metrics JSON: {json.dumps(metrics.content)}\n"
            "Explain trends using only provided metrics."
        ),
        system="You are the EuroTrans Data Analyst specialist.",
    )
    return {
        "metrics_findings": analysis.content,
        "provider": analysis.provider,
        "model": analysis.model,
        "events": [
            {
                "type": "mcp_tool_call",
                "summary": f"Data Analyst called {metrics.tool}",
                "invocation_id": metrics.invocation_id,
            },
            {"type": "data_analyst_complete", "summary": "Metrics analysis complete"},
        ],
        "sources": [metrics.citation()],
    }


def route_after_it_support(state: HealthState) -> str:
    plan = state.get("plan") or []
    if "application_owner" in plan:
        return "application_owner"
    if "cybersecurity" in plan:
        return "cybersecurity"
    if "data_analyst" in plan:
        return "data_analyst"
    return "supervisor_reconcile"


def route_after_application_owner(state: HealthState) -> str:
    plan = state.get("plan") or []
    if "cybersecurity" in plan:
        return "cybersecurity"
    if "data_analyst" in plan:
        return "data_analyst"
    return "supervisor_reconcile"


def route_after_cybersecurity(state: HealthState) -> str:
    plan = state.get("plan") or []
    if "data_analyst" in plan:
        return "data_analyst"
    return "supervisor_reconcile"


async def supervisor_reconcile(state: HealthState) -> dict[str, Any]:
    missing = []
    if "it_support" in (state.get("plan") or []) and not state.get("incident_findings"):
        missing.append("incident evidence")
    if "application_owner" in (state.get("plan") or []) and not state.get("application_findings"):
        missing.append("application evidence")
    provider = get_llm_provider(override=state.get("llm_provider_name") or "mock")
    analysis = await provider.complete(
        (
            f"Manager request: {state['request']}\n"
            f"Incident findings: {state.get('incident_findings', 'n/a')}\n"
            f"Application findings: {state.get('application_findings', 'n/a')}\n"
            f"Security findings: {state.get('security_findings', 'n/a')}\n"
            f"Metrics findings: {state.get('metrics_findings', 'n/a')}\n"
            f"Missing evidence: {', '.join(missing) if missing else 'none'}\n"
            "Produce an evidence-based weekly IT health report with actions requiring attention. "
            "State that controlled write actions require human approval."
        ),
        system="You are the EuroTrans IT Health Supervisor. Reconcile specialist findings without inventing facts.",
    )
    proposal = {
        "action_type": "propose_record_update",
        "payload": {
            "record": "weekly_it_health_draft",
            "summary": "Create internal draft weekly IT health action list",
        },
        "requires_approval": True,
    }
    return {
        "report": analysis.content
        + "\n\nProposed controlled action (pending approval): "
        + json.dumps(proposal),
        "provider": analysis.provider,
        "model": analysis.model,
        "events": [
            {
                "type": "model_completed",
                "summary": "Supervisor reconciliation completed",
                "provider": analysis.provider,
                "model": analysis.model,
                "usage": analysis.usage_dict(),
            },
            {
                "type": "approval_required",
                "summary": "Controlled write proposed; backend approval required before effect",
                "proposal": proposal,
            },
            {
                "type": "supervisor_reconcile",
                "summary": "Consolidated specialist outputs into management report",
            },
        ],
    }


def build_supervisor_graph():
    graph = StateGraph(HealthState)
    graph.add_node("supervisor_plan", supervisor_plan)
    graph.add_node("it_support", it_support_agent)
    graph.add_node("application_owner", application_owner_agent)
    graph.add_node("cybersecurity", cybersecurity_agent)
    graph.add_node("data_analyst", data_analyst_agent)
    graph.add_node("supervisor_reconcile", supervisor_reconcile)
    graph.set_entry_point("supervisor_plan")
    graph.add_conditional_edges(
        "supervisor_plan",
        route_after_plan,
        {
            "it_support": "it_support",
            "application_owner": "application_owner",
            "cybersecurity": "cybersecurity",
            "data_analyst": "data_analyst",
            "supervisor_reconcile": "supervisor_reconcile",
        },
    )
    graph.add_conditional_edges(
        "it_support",
        route_after_it_support,
        {
            "application_owner": "application_owner",
            "cybersecurity": "cybersecurity",
            "data_analyst": "data_analyst",
            "supervisor_reconcile": "supervisor_reconcile",
        },
    )
    graph.add_conditional_edges(
        "application_owner",
        route_after_application_owner,
        {
            "cybersecurity": "cybersecurity",
            "data_analyst": "data_analyst",
            "supervisor_reconcile": "supervisor_reconcile",
        },
    )
    graph.add_conditional_edges(
        "cybersecurity",
        route_after_cybersecurity,
        {
            "data_analyst": "data_analyst",
            "supervisor_reconcile": "supervisor_reconcile",
        },
    )
    graph.add_edge("data_analyst", "supervisor_reconcile")
    graph.add_edge("supervisor_reconcile", END)
    return graph.compile()


async def run_weekly_it_health(
    request: str,
    *,
    mcp_client: McpClient | None = None,
    llm_provider_name: str | None = None,
    prefer_stdio_mcp: bool = False,
) -> dict[str, Any]:
    client = mcp_client or get_mcp_client(prefer_stdio=prefer_stdio_mcp)
    app = build_supervisor_graph()
    return await app.ainvoke(
        {
            "request": request,
            "plan": [],
            "incident_findings": "",
            "application_findings": "",
            "security_findings": "",
            "metrics_findings": "",
            "report": "",
            "provider": "",
            "model": "",
            "events": [],
            "sources": [],
            "mcp_client": client,
            "llm_provider_name": llm_provider_name or "mock",
        }
    )


def extract_incident_ids(text: str) -> set[str]:
    return set(re.findall(r"INC-\d+", text))
