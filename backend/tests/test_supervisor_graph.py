"""Supervisor multi-agent workflow tests."""

from agents.supervisor_graph import run_weekly_it_health


def test_weekly_it_health_produces_report_and_citations():
    result = run_weekly_it_health("Weekly IT health please")
    assert "Incidents" in result["report"]
    assert "Applications" in result["report"]
    assert len(result["events"]) >= 3
    assert any(s["tool"] == "get_open_incidents" for s in result["sources"])
    assert any(s["tool"] == "get_application_health" for s in result["sources"])
