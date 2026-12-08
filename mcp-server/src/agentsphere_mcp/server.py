"""Genuine custom MCP server exposing narrowly scoped enterprise tools over stdio."""

from typing import Optional

from mcp.server.fastmcp import FastMCP

from agentsphere_mcp import tools

mcp = FastMCP("agentsphere-enterprise")


@mcp.tool()
def list_applications() -> str:
    """List approved applications in the EuroTrans inventory."""
    return tools.list_applications()


@mcp.tool()
def get_application_health(application_id: str) -> str:
    """Get health status for a single approved application."""
    return tools.get_application_health(application_id)


@mcp.tool()
def get_open_incidents(application_id: Optional[str] = None) -> str:
    """Retrieve open incidents, optionally filtered by application."""
    return tools.get_open_incidents(application_id)


@mcp.tool()
def get_license_utilization(application_id: str) -> str:
    """Get license utilization percentage for an application."""
    return tools.get_license_utilization(application_id)


@mcp.tool()
def get_expiring_token_metadata(days: int = 30) -> str:
    """Return expiring token metadata only — never token values."""
    return tools.get_expiring_token_metadata(days)


@mcp.tool()
def search_knowledge_base(query: str) -> str:
    """Search synthetic enterprise knowledge articles."""
    return tools.search_knowledge_base(query)


@mcp.tool()
def get_security_alerts() -> str:
    """Retrieve approved security alerts via CyberShield contract (mocked)."""
    return tools.get_security_alerts()


@mcp.tool()
def get_approved_business_metrics() -> str:
    """Retrieve approved business metrics via DataPulse contract (mocked)."""
    return tools.get_approved_business_metrics()


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
