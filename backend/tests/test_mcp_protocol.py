"""Genuine MCP stdio protocol integration tests."""

import pytest

from app.services.mcp_client import StdioMcpClient


@pytest.mark.asyncio
async def test_stdio_mcp_lists_and_calls_tool():
    client = StdioMcpClient()
    tools = await client.list_tools()
    assert "list_applications" in tools
    assert "get_open_incidents" in tools
    result = await client.call_tool("list_applications")
    assert result.protocol == "mcp-stdio"
    assert result.invocation_id
    assert "applications" in result.content
    assert result.content.get("synthetic") is True
