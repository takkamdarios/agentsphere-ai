"""MCP tool scope and response contract tests."""

import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from agentsphere_mcp import tools  # noqa: E402
from agentsphere_mcp.store import STORE  # noqa: E402


def setup_function() -> None:
    STORE.reset()


def test_list_applications_returns_synthetic_inventory():
    payload = json.loads(tools.list_applications())
    assert payload["synthetic"] is True
    assert len(payload["applications"]) >= 1


def test_expiring_token_metadata_never_includes_secret_value():
    payload = json.loads(tools.get_expiring_token_metadata())
    blob = json.dumps(payload).lower()
    assert "token_value" not in blob
    assert "secret" not in blob
    assert payload["tokens"][0]["token_id"]


def test_unknown_application_health_is_explicit_error():
    payload = json.loads(tools.get_application_health("missing-app"))
    assert payload["error"] == "application_not_found"


def test_store_mutation_affects_incident_tool():
    STORE.incidents = [
        {
            "incident_id": "INC-7777",
            "application_id": "app-erp-01",
            "severity": "high",
            "title": "Mutated fixture",
            "status": "open",
        }
    ]
    payload = json.loads(tools.get_open_incidents())
    assert payload["incidents"][0]["incident_id"] == "INC-7777"
    STORE.reset()
