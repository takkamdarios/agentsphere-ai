"""MCP tool scope and response contract tests."""

import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from agentsphere_mcp import server  # noqa: E402


def test_list_applications_returns_synthetic_inventory():
    payload = json.loads(server.list_applications())
    assert payload["synthetic"] is True
    assert len(payload["applications"]) >= 1


def test_expiring_token_metadata_never_includes_secret_value():
    payload = json.loads(server.get_expiring_token_metadata())
    blob = json.dumps(payload).lower()
    assert "token_value" not in blob
    assert "secret" not in blob
    assert payload["tokens"][0]["token_id"]


def test_unknown_application_health_is_explicit_error():
    payload = json.loads(server.get_application_health("missing-app"))
    assert payload["error"] == "application_not_found"
