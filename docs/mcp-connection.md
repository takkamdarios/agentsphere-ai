# MCP connection evidence

## Server

Custom stdio MCP server: `mcp-server/src/agentsphere_mcp/server.py`  
Package script: `agentsphere-mcp`  
Automated tests: `mcp-server/tests/test_tools.py` (3 passed locally on 2026-12-08)

## Cursor MCP config (local)

```json
{
  "mcpServers": {
    "agentsphere-enterprise": {
      "command": "D:/Project/agentsphere-ai/backend/.venv/Scripts/python.exe",
      "args": ["-m", "agentsphere_mcp.server"],
      "env": {
        "PYTHONPATH": "D:/Project/agentsphere-ai/mcp-server/src"
      }
    }
  }
}
```

## Verification status

| Check | Status |
|-------|--------|
| Tools narrowly scoped | Verified in code + unit tests |
| Token values never returned | Verified by test |
| Cursor IDE live tool call screenshot | Pending manual user confirmation after adding MCP config |

Do not mark OBJ-08 complete until a live Cursor tool invocation is recorded.
