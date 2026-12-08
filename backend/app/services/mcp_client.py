"""MCP protocol client for AgentSphere tool execution."""

from __future__ import annotations

import json
import os
import sys
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
MCP_SRC = REPO_ROOT / "mcp-server" / "src"


@dataclass
class McpToolResult:
    tool: str
    arguments: dict[str, Any]
    content: dict[str, Any]
    invocation_id: str
    protocol: str

    def citation(self) -> dict[str, Any]:
        label = self.tool
        if "applications" in self.content:
            label = f"{self.tool} ({len(self.content.get('applications', []))} apps)"
        elif "incidents" in self.content:
            label = f"{self.tool} ({len(self.content.get('incidents', []))} incidents)"
        return {
            "tool": self.tool,
            "label": label,
            "citation": f"mcp-call://{self.invocation_id}",
            "invocation_id": self.invocation_id,
            "protocol": self.protocol,
            "arguments": self.arguments,
        }


class McpClient(ABC):
    @abstractmethod
    async def list_tools(self) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> McpToolResult:
        raise NotImplementedError


class InProcessMcpClient(McpClient):
    """Same tool implementations as the MCP server (for deterministic unit tests only)."""

    protocol = "in-process"

    async def list_tools(self) -> list[str]:
        if str(MCP_SRC) not in sys.path:
            sys.path.insert(0, str(MCP_SRC))
        from agentsphere_mcp.tools import TOOL_HANDLERS

        return sorted(TOOL_HANDLERS.keys())

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> McpToolResult:
        if str(MCP_SRC) not in sys.path:
            sys.path.insert(0, str(MCP_SRC))
        from agentsphere_mcp.tools import TOOL_HANDLERS

        if name not in TOOL_HANDLERS:
            raise ValueError(f"Unknown MCP tool: {name}")
        args = arguments or {}
        raw = TOOL_HANDLERS[name](**args)
        return McpToolResult(
            tool=name,
            arguments=args,
            content=json.loads(raw),
            invocation_id=str(uuid.uuid4()),
            protocol=self.protocol,
        )


class StdioMcpClient(McpClient):
    """Genuine MCP stdio protocol client against the custom AgentSphere server."""

    protocol = "mcp-stdio"

    def __init__(self, python_executable: str | None = None):
        self.python_executable = python_executable or sys.executable

    async def _with_session(self, callback):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        env = os.environ.copy()
        env["PYTHONPATH"] = str(MCP_SRC) + os.pathsep + env.get("PYTHONPATH", "")
        params = StdioServerParameters(
            command=self.python_executable,
            args=["-m", "agentsphere_mcp.server"],
            env=env,
            cwd=str(REPO_ROOT / "mcp-server"),
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await callback(session)

    async def list_tools(self) -> list[str]:
        async def _list(session: Any) -> list[str]:
            result = await session.list_tools()
            return sorted(tool.name for tool in result.tools)

        return await self._with_session(_list)

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> McpToolResult:
        args = arguments or {}

        async def _call(session: Any) -> McpToolResult:
            result = await session.call_tool(name, args)
            text_parts: list[str] = []
            for item in result.content:
                text = getattr(item, "text", None)
                if text:
                    text_parts.append(text)
            payload = json.loads("".join(text_parts) or "{}")
            return McpToolResult(
                tool=name,
                arguments=args,
                content=payload,
                invocation_id=str(uuid.uuid4()),
                protocol=self.protocol,
            )

        return await self._with_session(_call)


def get_mcp_client(prefer_stdio: bool = True) -> McpClient:
    if prefer_stdio and (MCP_SRC / "agentsphere_mcp" / "server.py").exists():
        return StdioMcpClient()
    return InProcessMcpClient()
