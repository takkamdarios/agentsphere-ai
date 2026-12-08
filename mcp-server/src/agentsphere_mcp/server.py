"""Genuine custom MCP server with narrowly scoped enterprise tools."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("agentsphere-enterprise")

# Synthetic EuroTrans fixtures — labeled, non-sensitive portfolio data.
APPLICATIONS = [
    {
        "application_id": "app-erp-01",
        "name": "EuroTrans ERP",
        "owner": "Finance Ops",
        "health": "degraded",
        "license_utilization_pct": 86,
    },
    {
        "application_id": "app-itsm-02",
        "name": "ServiceDesk Pro",
        "owner": "IT Support",
        "health": "healthy",
        "license_utilization_pct": 71,
    },
    {
        "application_id": "app-idm-03",
        "name": "Identity Gateway",
        "owner": "Security",
        "health": "healthy",
        "license_utilization_pct": 64,
    },
]

INCIDENTS = [
    {
        "incident_id": "INC-2401",
        "application_id": "app-erp-01",
        "severity": "medium",
        "title": "Slow invoice posting batch",
        "status": "open",
    },
    {
        "incident_id": "INC-2402",
        "application_id": "app-itsm-02",
        "severity": "low",
        "title": "Email notification delay",
        "status": "open",
    },
]

KNOWLEDGE = [
    {
        "id": "kb-001",
        "title": "ERP batch performance checklist",
        "excerpt": "Validate job queue depth, DB locks and overnight window overlap.",
    },
    {
        "id": "kb-002",
        "title": "License renewal playbook",
        "excerpt": "Review utilization 60 days before renewal; escalate above 85%.",
    },
]

AUDIT_LOG: list[dict[str, Any]] = []


def _audit(tool: str, args: dict[str, Any]) -> None:
    AUDIT_LOG.append(
        {
            "tool": tool,
            "args": args,
            "at": datetime.now(UTC).isoformat(),
        }
    )


@mcp.tool()
def list_applications() -> str:
    """List approved applications in the EuroTrans inventory."""
    _audit("list_applications", {})
    return json.dumps({"applications": APPLICATIONS, "synthetic": True})


@mcp.tool()
def get_application_health(application_id: str) -> str:
    """Get health status for a single approved application."""
    _audit("get_application_health", {"application_id": application_id})
    app = next((a for a in APPLICATIONS if a["application_id"] == application_id), None)
    if app is None:
        return json.dumps({"error": "application_not_found", "application_id": application_id})
    return json.dumps(
        {
            "application_id": application_id,
            "health": app["health"],
            "checked_at": datetime.now(UTC).isoformat(),
            "synthetic": True,
        }
    )


@mcp.tool()
def get_open_incidents(application_id: str | None = None) -> str:
    """Retrieve open incidents, optionally filtered by application."""
    _audit("get_open_incidents", {"application_id": application_id})
    items = INCIDENTS
    if application_id:
        items = [i for i in INCIDENTS if i["application_id"] == application_id]
    return json.dumps({"incidents": items, "synthetic": True})


@mcp.tool()
def get_license_utilization(application_id: str) -> str:
    """Get license utilization percentage for an application."""
    _audit("get_license_utilization", {"application_id": application_id})
    app = next((a for a in APPLICATIONS if a["application_id"] == application_id), None)
    if app is None:
        return json.dumps({"error": "application_not_found"})
    return json.dumps(
        {
            "application_id": application_id,
            "utilization_pct": app["license_utilization_pct"],
            "synthetic": True,
        }
    )


@mcp.tool()
def get_expiring_token_metadata(days: int = 30) -> str:
    """Return expiring token metadata only — never token values."""
    _audit("get_expiring_token_metadata", {"days": days})
    return json.dumps(
        {
            "tokens": [
                {
                    "token_id": "tok-meta-91",
                    "application_id": "app-idm-03",
                    "expires_in_days": 12,
                    "owner": "integration-bot",
                    "scopes": ["read:apps"],
                }
            ],
            "note": "Token values are never exposed",
            "synthetic": True,
        }
    )


@mcp.tool()
def search_knowledge_base(query: str) -> str:
    """Search synthetic enterprise knowledge articles."""
    _audit("search_knowledge_base", {"query": query})
    q = query.lower()
    hits = [k for k in KNOWLEDGE if q in k["title"].lower() or q in k["excerpt"].lower()]
    if not hits:
        hits = KNOWLEDGE[:1]
    return json.dumps({"results": hits, "synthetic": True})


@mcp.tool()
def get_security_alerts() -> str:
    """Retrieve approved security alerts via CyberShield contract (mocked)."""
    _audit("get_security_alerts", {})
    return json.dumps(
        {
            "alerts": [
                {
                    "risk_id": "RISK-110",
                    "severity": "medium",
                    "title": "Elevated failed VPN logins",
                    "source": "cybershield-mock",
                }
            ],
            "synthetic": True,
        }
    )


@mcp.tool()
def get_approved_business_metrics() -> str:
    """Retrieve approved business metrics via DataPulse contract (mocked)."""
    _audit("get_approved_business_metrics", {})
    return json.dumps(
        {
            "metrics": [
                {"name": "mttr_hours", "value": 4.2, "period": "7d"},
                {"name": "open_incidents", "value": 2, "period": "current"},
            ],
            "source": "datapulse-mock",
            "synthetic": True,
        }
    )


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
