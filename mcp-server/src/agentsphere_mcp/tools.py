"""Narrowly scoped enterprise tool implementations shared by MCP server and tests."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any, Optional

from agentsphere_mcp.store import STORE, EnterpriseStore


def list_applications(store: EnterpriseStore = STORE) -> str:
    store.audit("list_applications", {})
    return json.dumps({"applications": store.applications, "synthetic": True})


def get_application_health(application_id: str, store: EnterpriseStore = STORE) -> str:
    store.audit("get_application_health", {"application_id": application_id})
    app = next((a for a in store.applications if a["application_id"] == application_id), None)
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


def get_open_incidents(application_id: Optional[str] = None, store: EnterpriseStore = STORE) -> str:
    store.audit("get_open_incidents", {"application_id": application_id})
    items = store.incidents
    if application_id:
        items = [i for i in store.incidents if i["application_id"] == application_id]
    return json.dumps({"incidents": items, "synthetic": True})


def get_license_utilization(application_id: str, store: EnterpriseStore = STORE) -> str:
    store.audit("get_license_utilization", {"application_id": application_id})
    app = next((a for a in store.applications if a["application_id"] == application_id), None)
    if app is None:
        return json.dumps({"error": "application_not_found"})
    return json.dumps(
        {
            "application_id": application_id,
            "utilization_pct": app["license_utilization_pct"],
            "synthetic": True,
        }
    )


def get_expiring_token_metadata(days: int = 30, store: EnterpriseStore = STORE) -> str:
    store.audit("get_expiring_token_metadata", {"days": days})
    tokens = [t for t in store.tokens if int(t.get("expires_in_days", 999)) <= days]
    return json.dumps(
        {
            "tokens": tokens,
            "note": "Token values are never exposed",
            "synthetic": True,
        }
    )


def search_knowledge_base(query: str, store: EnterpriseStore = STORE) -> str:
    store.audit("search_knowledge_base", {"query": query})
    q = query.lower()
    hits = [k for k in store.knowledge if q in k["title"].lower() or q in k["excerpt"].lower()]
    return json.dumps({"results": hits, "synthetic": True})


def get_security_alerts(store: EnterpriseStore = STORE) -> str:
    store.audit("get_security_alerts", {})
    return json.dumps({"alerts": store.alerts, "synthetic": True})


def get_approved_business_metrics(store: EnterpriseStore = STORE) -> str:
    store.audit("get_approved_business_metrics", {})
    return json.dumps(
        {"metrics": store.metrics, "source": "datapulse-mock", "synthetic": True}
    )


TOOL_HANDLERS: dict[str, Any] = {
    "list_applications": lambda **_: list_applications(),
    "get_application_health": lambda **kwargs: get_application_health(
        kwargs["application_id"]
    ),
    "get_open_incidents": lambda **kwargs: get_open_incidents(
        kwargs.get("application_id")
    ),
    "get_license_utilization": lambda **kwargs: get_license_utilization(
        kwargs["application_id"]
    ),
    "get_expiring_token_metadata": lambda **kwargs: get_expiring_token_metadata(
        int(kwargs.get("days", 30))
    ),
    "search_knowledge_base": lambda **kwargs: search_knowledge_base(kwargs["query"]),
    "get_security_alerts": lambda **_: get_security_alerts(),
    "get_approved_business_metrics": lambda **_: get_approved_business_metrics(),
}
