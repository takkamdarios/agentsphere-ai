"""LangGraph supervisor workflow for weekly IT health (portfolio demo)."""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph import END, StateGraph


def _append(left: list[dict[str, Any]] | None, right: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    return (left or []) + (right or [])


class HealthState(TypedDict):
    request: str
    incident_findings: str
    application_findings: str
    report: str
    events: Annotated[list[dict[str, Any]], _append]
    sources: Annotated[list[dict[str, Any]], _append]


def supervisor_plan(state: HealthState) -> dict[str, Any]:
    return {
        "events": [
            {
                "type": "supervisor_plan",
                "summary": "Delegated incident and application analysis tasks",
            }
        ],
    }


def it_support_agent(state: HealthState) -> dict[str, Any]:
    findings = (
        "Open incidents: INC-2401 (ERP medium), INC-2402 (ServiceDesk low). "
        "Recommended safe triage using synthetic knowledge checklist."
    )
    return {
        "incident_findings": findings,
        "events": [{"type": "it_support_complete", "summary": "Incident analysis complete"}],
        "sources": [
            {
                "tool": "get_open_incidents",
                "label": "Open incident list",
                "citation": "mcp://agentsphere/get_open_incidents",
            },
            {
                "tool": "search_knowledge_base",
                "label": "ERP batch performance checklist",
                "citation": "mcp://agentsphere/search_knowledge_base#kb-001",
            },
        ],
    }


def application_owner_agent(state: HealthState) -> dict[str, Any]:
    findings = (
        "EuroTrans ERP health=degraded, license utilization=86%. "
        "Identity Gateway token metadata expires in 12 days (value not exposed)."
    )
    return {
        "application_findings": findings,
        "events": [
            {"type": "application_owner_complete", "summary": "Application analysis complete"}
        ],
        "sources": [
            {
                "tool": "get_application_health",
                "label": "ERP health",
                "citation": "mcp://agentsphere/get_application_health#app-erp-01",
            },
            {
                "tool": "get_license_utilization",
                "label": "ERP license utilization",
                "citation": "mcp://agentsphere/get_license_utilization#app-erp-01",
            },
            {
                "tool": "get_expiring_token_metadata",
                "label": "Expiring token metadata",
                "citation": "mcp://agentsphere/get_expiring_token_metadata",
            },
        ],
    }


def supervisor_reconcile(state: HealthState) -> dict[str, Any]:
    report = (
        "Weekly IT health (evidence-based):\n"
        f"- Incidents: {state.get('incident_findings', '')}\n"
        f"- Applications: {state.get('application_findings', '')}\n"
        "- Missing evidence: none for this synthetic demo.\n"
        "- Human review: required before any write/update actions."
    )
    return {
        "report": report,
        "events": [
            {
                "type": "supervisor_reconcile",
                "summary": "Consolidated specialist outputs into management report",
            }
        ],
    }


def build_supervisor_graph():
    graph = StateGraph(HealthState)
    graph.add_node("supervisor_plan", supervisor_plan)
    graph.add_node("it_support", it_support_agent)
    graph.add_node("application_owner", application_owner_agent)
    graph.add_node("supervisor_reconcile", supervisor_reconcile)
    graph.set_entry_point("supervisor_plan")
    graph.add_edge("supervisor_plan", "it_support")
    graph.add_edge("it_support", "application_owner")
    graph.add_edge("application_owner", "supervisor_reconcile")
    graph.add_edge("supervisor_reconcile", END)
    return graph.compile()


def run_weekly_it_health(request: str) -> dict[str, Any]:
    app = build_supervisor_graph()
    return app.invoke(
        {
            "request": request,
            "incident_findings": "",
            "application_findings": "",
            "report": "",
            "events": [],
            "sources": [],
        }
    )
