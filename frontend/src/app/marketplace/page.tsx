"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { Agent, fetchAgents } from "@/lib/api";

export default function MarketplacePage() {
  const [agents, setAgents] = useState<Agent[]>([]);

  useEffect(() => {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) return;
    fetchAgents(token).then(setAgents).catch(() => setAgents([]));
  }, []);

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-3xl">Agent marketplace</h1>
        <p className="mt-2 text-slate-600">
          Browse organization agents by department. Publish only after validation.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {agents.map((agent) => (
          <article
            key={agent.id}
            className="rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel"
          >
            <p className="text-xs uppercase tracking-wide text-slate-500">{agent.department}</p>
            <h2 className="mt-2 text-lg font-semibold">{agent.name}</h2>
            <p className="mt-2 text-sm text-slate-600">{agent.description}</p>
            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs text-slate-500">{agent.status}</span>
              <Link href={`/agents/${agent.id}`} className="text-sm font-medium text-ai">
                Open
              </Link>
            </div>
          </article>
        ))}
        {agents.length === 0 ? (
          <p className="text-sm text-slate-500">No published agents yet.</p>
        ) : null}
      </div>
    </AppShell>
  );
}
