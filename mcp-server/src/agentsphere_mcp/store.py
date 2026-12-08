"""Mutable EuroTrans enterprise fixture store for MCP tools and tests."""

from __future__ import annotations

import copy
from datetime import UTC, datetime
from typing import Any


def _default_applications() -> list[dict[str, Any]]:
    return [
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


def _default_incidents() -> list[dict[str, Any]]:
    return [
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


def _default_knowledge() -> list[dict[str, Any]]:
    return [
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


def _default_tokens() -> list[dict[str, Any]]:
    return [
        {
            "token_id": "tok-meta-91",
            "application_id": "app-idm-03",
            "expires_in_days": 12,
            "owner": "integration-bot",
            "scopes": ["read:apps"],
        }
    ]


def _default_alerts() -> list[dict[str, Any]]:
    return [
        {
            "risk_id": "RISK-110",
            "severity": "medium",
            "title": "Elevated failed VPN logins",
            "source": "cybershield-mock",
        }
    ]


def _default_metrics() -> list[dict[str, Any]]:
    return [
        {"name": "mttr_hours", "value": 4.2, "period": "7d"},
        {"name": "open_incidents", "value": 2, "period": "current"},
    ]


class EnterpriseStore:
    """In-memory synthetic enterprise data. Tests may mutate and reset this store."""

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.applications = _default_applications()
        self.incidents = _default_incidents()
        self.knowledge = _default_knowledge()
        self.tokens = _default_tokens()
        self.alerts = _default_alerts()
        self.metrics = _default_metrics()
        self.audit_log: list[dict[str, Any]] = []

    def audit(self, tool: str, args: dict[str, Any]) -> None:
        self.audit_log.append(
            {"tool": tool, "args": args, "at": datetime.now(UTC).isoformat()}
        )

    def snapshot(self) -> dict[str, Any]:
        return {
            "applications": copy.deepcopy(self.applications),
            "incidents": copy.deepcopy(self.incidents),
            "tokens": copy.deepcopy(self.tokens),
        }


STORE = EnterpriseStore()
