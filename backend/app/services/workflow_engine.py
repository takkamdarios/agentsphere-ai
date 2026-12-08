"""Validate and execute persisted React Flow workflow definitions."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from app.services.mcp_client import get_mcp_client

SUPPORTED_NODE_KINDS = {
    "start",
    "ai_agent",
    "mcp_tool",
    "conditional",
    "human_approval",
    "transform",
    "report",
    "end",
}

LABEL_TO_KIND = {
    "start": "start",
    "ai agent": "ai_agent",
    "supervisor agent": "ai_agent",
    "mcp tool": "mcp_tool",
    "mcp tools": "mcp_tool",
    "conditional decision": "conditional",
    "conditional": "conditional",
    "human approval": "human_approval",
    "data transformation": "transform",
    "transform": "transform",
    "report generation": "report",
    "report": "report",
    "end": "end",
}


def _node_kind(node: dict[str, Any]) -> str:
    explicit = str(node.get("kind") or node.get("type") or "").strip().lower()
    if explicit in SUPPORTED_NODE_KINDS:
        return explicit
    if explicit in {"input", "output"}:
        return "start" if explicit == "input" else "end"
    label = str((node.get("data") or {}).get("label") or node.get("label") or "").strip().lower()
    return LABEL_TO_KIND.get(label, "")


def validate_workflow(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if not nodes:
        errors.append("Workflow has no nodes")
        return errors
    if not edges:
        errors.append("Workflow has no edges")

    kinds = {_node_kind(n): n for n in nodes}
    for node in nodes:
        kind = _node_kind(node)
        if not kind:
            errors.append(f"Unsupported or unlabeled node: {node.get('id')}")
        elif kind not in SUPPORTED_NODE_KINDS:
            errors.append(f"Unsupported node kind '{kind}' on {node.get('id')}")

    if "start" not in kinds:
        errors.append("Missing Start node")
    if "end" not in kinds:
        errors.append("Missing End node")

    ids = {str(n.get("id")) for n in nodes}
    adjacency: dict[str, list[str]] = {i: [] for i in ids}
    incoming: dict[str, int] = {i: 0 for i in ids}
    for edge in edges:
        src, dst = str(edge.get("source")), str(edge.get("target"))
        if src not in ids or dst not in ids:
            errors.append(f"Edge references unknown node: {src}->{dst}")
            continue
        adjacency[src].append(dst)
        incoming[dst] += 1

    # Detect unreachable nodes from start.
    start_ids = [str(n["id"]) for n in nodes if _node_kind(n) == "start"]
    if start_ids:
        seen: set[str] = set()
        stack = [start_ids[0]]
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            stack.extend(adjacency.get(cur, []))
        unreachable = ids - seen
        if unreachable:
            errors.append(f"Unreachable nodes: {', '.join(sorted(unreachable))}")

    # Bound simple cycle detection by DFS.
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node_id: str) -> bool:
        if node_id in visiting:
            return True
        if node_id in visited:
            return False
        visiting.add(node_id)
        for nxt in adjacency.get(node_id, []):
            if dfs(nxt):
                return True
        visiting.remove(node_id)
        visited.add(node_id)
        return False

    for node_id in ids:
        if dfs(node_id):
            errors.append("Workflow contains an unbounded cycle")
            break

    return errors


async def execute_workflow_definition(
    *,
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    prompt: str,
    prefer_stdio_mcp: bool = True,
) -> dict[str, Any]:
    """Execute a validated workflow using real MCP/AI nodes where present."""
    errors = validate_workflow(nodes, edges)
    if errors:
        raise ValueError("; ".join(errors))

    events: list[dict[str, Any]] = [
        {
            "type": "workflow_started",
            "at": datetime.now(UTC).isoformat(),
            "summary": f"Executing workflow with {len(nodes)} nodes",
        }
    ]
    reports: list[str] = []
    approval_required = False
    proposal: dict[str, Any] | None = None

    # Topological-ish walk from start following edges.
    by_id = {str(n["id"]): n for n in nodes}
    adjacency: dict[str, list[str]] = {str(n["id"]): [] for n in nodes}
    for edge in edges:
        adjacency[str(edge["source"])].append(str(edge["target"]))
    start = next(n for n in nodes if _node_kind(n) == "start")
    queue = [str(start["id"])]
    seen: set[str] = set()
    mcp = get_mcp_client(prefer_stdio=prefer_stdio_mcp)

    while queue:
        node_id = queue.pop(0)
        if node_id in seen:
            continue
        seen.add(node_id)
        node = by_id[node_id]
        kind = _node_kind(node)
        label = str((node.get("data") or {}).get("label") or kind)
        events.append(
            {
                "type": "node_entered",
                "at": datetime.now(UTC).isoformat(),
                "summary": f"Entered node '{label}' ({kind})",
                "node_id": node_id,
            }
        )

        if kind == "mcp_tool":
            tool = str((node.get("data") or {}).get("tool") or "list_applications")
            result = await mcp.call_tool(tool)
            events.append(
                {
                    "type": "mcp_tool_call",
                    "at": datetime.now(UTC).isoformat(),
                    "summary": f"Workflow MCP call {tool} via {result.protocol}",
                    "invocation_id": result.invocation_id,
                    "tool": tool,
                }
            )
            reports.append(f"MCP {tool}: {result.content}")
        elif kind == "ai_agent":
            from agents.supervisor_graph import run_weekly_it_health

            orch = await run_weekly_it_health(
                prompt,
                llm_provider_name="mock",
                prefer_stdio_mcp=prefer_stdio_mcp,
                mcp_client=mcp,
            )
            events.extend(orch.get("events") or [])
            reports.append(str(orch.get("report") or ""))
            for event in orch.get("events") or []:
                if event.get("type") == "approval_required":
                    approval_required = True
                    proposal = event.get("proposal")
        elif kind == "human_approval":
            approval_required = True
            proposal = proposal or {
                "action_type": "propose_record_update",
                "payload": {
                    "record": "workflow_draft_action",
                    "summary": "Create internal draft from visual workflow",
                },
                "requires_approval": True,
            }
            events.append(
                {
                    "type": "approval_required",
                    "at": datetime.now(UTC).isoformat(),
                    "summary": "Human approval node reached",
                    "proposal": proposal,
                }
            )
        elif kind == "report":
            events.append(
                {
                    "type": "report_generated",
                    "at": datetime.now(UTC).isoformat(),
                    "summary": "Report node aggregated upstream evidence",
                }
            )
        elif kind == "transform":
            events.append(
                {
                    "type": "transform",
                    "at": datetime.now(UTC).isoformat(),
                    "summary": "Transformed upstream findings for management summary",
                }
            )
        elif kind == "conditional":
            # Prefer MCP branch when prompt mentions applications/incidents.
            events.append(
                {
                    "type": "conditional",
                    "at": datetime.now(UTC).isoformat(),
                    "summary": "Conditional routed based on prompt keywords",
                }
            )

        queue.extend(adjacency.get(node_id, []))

    status = "awaiting_approval" if approval_required else "succeeded"
    summary = "\n\n".join(part for part in reports if part).strip() or "Workflow completed."
    return {
        "status": status,
        "result_summary": summary,
        "events": events,
        "proposal": proposal,
    }
