# AgentSphere MCP Server

Custom Model Context Protocol server exposing narrowly scoped, audited enterprise tools.

## Tools

- `list_applications`
- `get_application_health`
- `get_open_incidents`
- `get_license_utilization`
- `get_expiring_token_metadata` (metadata only — never token values)
- `search_knowledge_base`
- `get_security_alerts` (CyberShield mock adapter)
- `get_approved_business_metrics` (DataPulse mock adapter)

No unrestricted shell, arbitrary SQL, credential access or unrestricted HTTP is exposed.

## Local run

```bash
cd mcp-server
pip install -e .
agentsphere-mcp
```

## Connect from Cursor

Add to MCP settings (stdio):

```json
{
  "mcpServers": {
    "agentsphere-enterprise": {
      "command": "python",
      "args": ["-m", "agentsphere_mcp.server"],
      "cwd": "D:/Project/agentsphere-ai/mcp-server/src"
    }
  }
}
```

Or use the installed console script `agentsphere-mcp` after `pip install -e .`.

## Data note

Fixtures are synthetic EuroTrans Group records for portfolio demonstration.
