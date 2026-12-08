"""Supervisor multi-agent workflow tests using mutable MCP store evidence."""

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
MCP_SRC = REPO_ROOT / "mcp-server" / "src"
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(MCP_SRC))

from agents.supervisor_graph import extract_incident_ids, run_weekly_it_health
from agentsphere_mcp.store import STORE
from app.services.mcp_client import InProcessMcpClient


@pytest.mark.asyncio
async def test_weekly_it_health_uses_mcp_and_produces_report():
    STORE.reset()
    result = await run_weekly_it_health(
        "Prepare weekly IT health with incidents and applications",
        mcp_client=InProcessMcpClient(),
        llm_provider_name="mock",
        prefer_stdio_mcp=False,
    )
    assert result["report"]
    assert any(e["type"] == "mcp_tool_call" for e in result["events"])
    assert any(s.get("protocol") in {"in-process", "mcp-stdio"} for s in result["sources"])
    assert "it_support" in result["plan"]
    assert "application_owner" in result["plan"]


@pytest.mark.asyncio
async def test_changing_incidents_changes_analysis():
    STORE.reset()
    baseline = await run_weekly_it_health(
        "Review open incidents for weekly health",
        mcp_client=InProcessMcpClient(),
        llm_provider_name="mock",
    )
    baseline_ids = extract_incident_ids(baseline["incident_findings"] + baseline["report"])

    STORE.incidents = [
        {
            "incident_id": "INC-9999",
            "application_id": "app-erp-01",
            "severity": "high",
            "title": "Critical ERP outage",
            "status": "open",
        }
    ]
    changed = await run_weekly_it_health(
        "Review open incidents for weekly health",
        mcp_client=InProcessMcpClient(),
        llm_provider_name="mock",
    )
    changed_ids = extract_incident_ids(changed["incident_findings"] + changed["report"])
    assert "INC-9999" in changed_ids
    assert "INC-9999" not in baseline_ids
    STORE.reset()


@pytest.mark.asyncio
async def test_changing_license_utilization_changes_analysis():
    STORE.reset()
    STORE.applications[0]["license_utilization_pct"] = 42
    low = await run_weekly_it_health(
        "Review application license utilization",
        mcp_client=InProcessMcpClient(),
        llm_provider_name="mock",
    )
    STORE.applications[0]["license_utilization_pct"] = 97
    high = await run_weekly_it_health(
        "Review application license utilization",
        mcp_client=InProcessMcpClient(),
        llm_provider_name="mock",
    )
    assert "42" in (low["application_findings"] + low["report"])
    assert "97" in (high["application_findings"] + high["report"])
    STORE.reset()
