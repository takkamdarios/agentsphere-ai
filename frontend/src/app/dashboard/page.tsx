"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { Agent, DashboardStats, User, fetchAgents, fetchMe, fetchStats } from "@/lib/api";

export default function DashboardPage() {
  const [user, setUser] = useState<User | null>(null);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      queueMicrotask(() => setError("Not signed in. Use the login page first."));
      return;
    }
    let cancelled = false;
    Promise.all([fetchMe(token), fetchStats(token), fetchAgents(token)])
      .then(([me, dashboard, list]) => {
        if (cancelled) return;
        setUser(me);
        setStats(dashboard);
        setAgents(list);
      })
      .catch(() => {
        if (!cancelled) {
          setError("Unable to load dashboard. Is the API running on :8000?");
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <AppShell userName={user?.full_name}>
      <div className="mb-8">
        <h1 className="font-display text-3xl text-navy-950 dark:text-white">Operations dashboard</h1>
        <p className="mt-2 text-slate-600 dark:text-slate-300">
          Live counts from your organization records. Seeded demo metrics are labeled.
        </p>
      </div>

      {error ? (
        <div className="mb-6 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
          {error}{" "}
          <Link href="/login" className="underline">
            Sign in
          </Link>
        </div>
      ) : null}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: "Agents", value: stats?.agent_count ?? "—", note: stats?.seeded ? "includes seeded" : "" },
          { label: "Executions", value: stats?.execution_count ?? "—" },
          {
            label: "Success / failure",
            value: stats ? `${stats.success_count}/${stats.failure_count}` : "—",
          },
          { label: "Pending approvals", value: stats?.pending_approvals ?? "—" },
        ].map((card) => (
          <div
            key={card.label}
            className="rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel"
          >
            <p className="text-sm text-slate-500">{card.label}</p>
            <p className="mt-2 font-display text-3xl">{card.value}</p>
            {card.note ? <p className="mt-1 text-xs text-slate-400">{card.note}</p> : null}
          </div>
        ))}
      </div>

      <section className="mt-8 rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel">
        <div className="mb-4 flex items-center justify-between gap-3">
          <h2 className="text-lg font-semibold">Recent agents</h2>
          <Link href="/builder" className="text-sm font-medium text-ai">
            Create agent
          </Link>
        </div>
        {agents.length === 0 ? (
          <p className="text-sm text-slate-500">No agents yet. Create one in the builder.</p>
        ) : (
          <ul className="divide-y divide-[var(--border)]">
            {agents.map((agent) => (
              <li key={agent.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div>
                  <p className="font-medium">{agent.name}</p>
                  <p className="text-sm text-slate-500">
                    {agent.department} · {agent.provider}/{agent.model} · v{agent.version}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-ai-soft px-3 py-1 text-xs font-medium text-ai">
                    {agent.status}
                  </span>
                  <Link
                    href={`/agents/${agent.id}`}
                    className="rounded-lg border border-[var(--border)] px-3 py-1.5 text-sm"
                  >
                    Open
                  </Link>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
    </AppShell>
  );
}
