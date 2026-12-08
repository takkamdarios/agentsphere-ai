"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { Approval, decideApproval, fetchApprovals } from "@/lib/api";

export default function ApprovalsPage() {
  const [items, setItems] = useState<Approval[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  async function load(token: string) {
    const data = await fetchApprovals(token);
    setItems(data);
  }

  useEffect(() => {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      queueMicrotask(() => setError("Sign in as reviewer or administrator to manage approvals."));
      return;
    }
    let cancelled = false;
    queueMicrotask(() => {
      load(token).catch(() => {
        if (!cancelled) {
          setError("Unable to load approvals. Reviewer role required and API must be running.");
        }
      });
    });
    return () => {
      cancelled = true;
    };
  }, []);

  async function onDecide(id: string, approve: boolean) {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) return;
    setBusyId(id);
    setError(null);
    try {
      await decideApproval(token, id, approve, approve ? "Approved in UI" : "Rejected in UI");
      await load(token);
    } catch {
      setError("Decision failed. Check role permissions.");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-3xl">Approval center</h1>
        <p className="mt-2 text-slate-600">
          Controlled write actions are blocked server-side until a reviewer decides. Decisions are
          audited.
        </p>
      </div>

      {error ? (
        <p className="mb-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
          {error}
        </p>
      ) : null}

      <div className="space-y-3">
        {items.length === 0 && !error ? (
          <p className="rounded-2xl border border-dashed border-[var(--border)] bg-surface-elevated p-6 text-sm text-slate-500">
            No approval requests yet. Run an agent with an approval-gated tool to create one.
          </p>
        ) : null}
        {items.map((item) => (
          <article
            key={item.id}
            className="rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel"
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="font-semibold">{item.action_type}</p>
                <p className="text-sm text-slate-500">
                  Run {item.run_id} · requested by {item.requested_by}
                </p>
              </div>
              <span className="rounded-full bg-ai-soft px-3 py-1 text-xs font-medium text-ai">
                {item.status}
              </span>
            </div>
            <pre className="mt-3 overflow-x-auto rounded-lg bg-slate-50 p-3 text-xs text-slate-700">
              {JSON.stringify(item.action_payload, null, 2)}
            </pre>
            {item.status === "pending" ? (
              <div className="mt-4 flex gap-2">
                <button
                  type="button"
                  disabled={busyId === item.id}
                  onClick={() => onDecide(item.id, true)}
                  className="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white disabled:opacity-60"
                >
                  Approve
                </button>
                <button
                  type="button"
                  disabled={busyId === item.id}
                  onClick={() => onDecide(item.id, false)}
                  className="rounded-lg border border-[var(--border)] px-3 py-2 text-sm font-semibold disabled:opacity-60"
                >
                  Reject
                </button>
              </div>
            ) : (
              <p className="mt-3 text-sm text-slate-500">
                {item.status} by {item.decided_by || "n/a"} — {item.decision_note || "no note"}
              </p>
            )}
          </article>
        ))}
      </div>
    </AppShell>
  );
}
