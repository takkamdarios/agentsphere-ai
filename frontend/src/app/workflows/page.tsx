"use client";

import { useCallback, useMemo, useState } from "react";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  addEdge,
  useEdgesState,
  useNodesState,
  type Connection,
  type Edge,
  type Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { AppShell } from "@/components/AppShell";

const initialNodes: Node[] = [
  { id: "start", position: { x: 40, y: 120 }, data: { label: "Start" }, type: "input" },
  { id: "supervisor", position: { x: 240, y: 120 }, data: { label: "Supervisor agent" } },
  { id: "mcp", position: { x: 460, y: 40 }, data: { label: "MCP tools" } },
  { id: "approval", position: { x: 460, y: 200 }, data: { label: "Human approval" } },
  { id: "report", position: { x: 680, y: 120 }, data: { label: "Report" } },
  { id: "end", position: { x: 880, y: 120 }, data: { label: "End" }, type: "output" },
];

const initialEdges: Edge[] = [
  { id: "e1", source: "start", target: "supervisor" },
  { id: "e2", source: "supervisor", target: "mcp" },
  { id: "e3", source: "supervisor", target: "approval" },
  { id: "e4", source: "mcp", target: "report" },
  { id: "e5", source: "approval", target: "report" },
  { id: "e6", source: "report", target: "end" },
];

export default function WorkflowsPage() {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [validated, setValidated] = useState<string | null>(null);

  const onConnect = useCallback(
    (connection: Connection) => setEdges((eds) => addEdge(connection, eds)),
    [setEdges],
  );

  const nodeTypesPresent = useMemo(() => new Set(nodes.map((n) => String(n.data.label))), [nodes]);

  function validateWorkflow() {
    const required = ["Start", "Supervisor agent", "End"];
    const missing = required.filter((label) => !nodeTypesPresent.has(label));
    if (missing.length) {
      setValidated(`Invalid: missing ${missing.join(", ")}`);
      return;
    }
    if (!edges.length) {
      setValidated("Invalid: no edges");
      return;
    }
    setValidated(`Valid visual workflow · ${nodes.length} nodes · ${edges.length} edges`);
  }

  return (
    <AppShell>
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="font-display text-3xl">Workflow editor</h1>
          <p className="mt-2 text-slate-600">
            React Flow canvas for start, agent, MCP, approval, report and end nodes. Validate before
            execution.
          </p>
        </div>
        <button
          type="button"
          onClick={validateWorkflow}
          className="rounded-lg bg-ai px-4 py-2 text-sm font-semibold text-white"
        >
          Validate workflow
        </button>
      </div>
      {validated ? <p className="mb-3 text-sm text-slate-700">{validated}</p> : null}
      <div className="h-[520px] overflow-hidden rounded-2xl border border-[var(--border)] bg-surface-elevated shadow-panel">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          fitView
        >
          <MiniMap />
          <Controls />
          <Background gap={16} size={1} />
        </ReactFlow>
      </div>
      <p className="mt-3 text-xs text-slate-500">
        Persistence of custom graphs to the agent `workflow` JSON field is next; this editor validates
        structure locally.
      </p>
    </AppShell>
  );
}
