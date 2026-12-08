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
import { executeWorkflow, saveWorkflow } from "@/lib/api";

const initialNodes: Node[] = [
  { id: "start", position: { x: 40, y: 120 }, data: { label: "Start" }, type: "input" },
  { id: "supervisor", position: { x: 240, y: 120 }, data: { label: "Supervisor agent" } },
  { id: "mcp", position: { x: 460, y: 40 }, data: { label: "MCP tools", tool: "list_applications" } },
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
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [execution, setExecution] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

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
      return false;
    }
    if (!edges.length) {
      setValidated("Invalid: no edges");
      return false;
    }
    setValidated(`Valid visual workflow · ${nodes.length} nodes · ${edges.length} edges`);
    return true;
  }

  async function onSave() {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      setValidated("Sign in required to persist workflows.");
      return;
    }
    if (!validateWorkflow()) return;
    setBusy(true);
    setExecution(null);
    try {
      const saved = await saveWorkflow(token, {
        name: "Weekly IT Health Visual Workflow",
        description: "React Flow definition executed by the backend workflow engine",
        nodes,
        edges,
        status: "published",
      });
      setWorkflowId(saved.id);
      setValidated(`Saved workflow ${saved.id} · version ${saved.version}`);
    } catch {
      setValidated("Save failed. Creator role and API required.");
    } finally {
      setBusy(false);
    }
  }

  async function onExecute() {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      setExecution("Sign in required.");
      return;
    }
    setBusy(true);
    try {
      let id = workflowId;
      if (!id) {
        const saved = await saveWorkflow(token, {
          name: "Weekly IT Health Visual Workflow",
          description: "Auto-saved before execution",
          nodes,
          edges,
          status: "published",
        });
        id = saved.id;
        setWorkflowId(id);
      }
      const result = await executeWorkflow(
        token,
        id,
        "Prepare a weekly IT application health report with incidents and license risks.",
      );
      setExecution(
        `Status: ${String(result.status)} · run ${String(result.workflow_run_id)}` +
          (result.approval_id ? ` · approval ${String(result.approval_id)}` : ""),
      );
    } catch {
      setExecution("Execution failed. Check API logs and authentication.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="font-display text-3xl">Workflow editor</h1>
          <p className="mt-2 text-slate-600">
            Persist React Flow graphs and execute them on the backend with MCP and approval nodes.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={validateWorkflow}
            className="rounded-lg border border-[var(--border)] bg-white px-4 py-2 text-sm font-semibold text-slate-800"
          >
            Validate
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={onSave}
            className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
          >
            Save workflow
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={onExecute}
            className="rounded-lg bg-ai px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
          >
            Execute workflow
          </button>
        </div>
      </div>
      {validated ? <p className="mb-3 text-sm text-slate-700">{validated}</p> : null}
      {execution ? <p className="mb-3 text-sm text-emerald-800">{execution}</p> : null}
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
    </AppShell>
  );
}
