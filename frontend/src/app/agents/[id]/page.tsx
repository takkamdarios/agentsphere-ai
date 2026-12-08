"use client";

import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { Agent, fetchAgents, runAgent } from "@/lib/api";

type RunResult = {
  id?: string;
  status?: string;
  result_summary?: string;
  events?: Array<{ type: string; summary: string }>;
  sources?: Array<{ label: string; citation: string }>;
  error?: string;
  duration_ms?: number;
};

export default function AgentDetailPage() {
  const params = useParams<{ id: string }>();
  const [agent, setAgent] = useState<Agent | null>(null);
  const [prompt, setPrompt] = useState(
    "Prepare the weekly IT health summary for management with evidence.",
  );
  const [run, setRun] = useState<RunResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("agentsphere_token");
    if (!token) return;
    fetchAgents(token)
      .then((agents) => setAgent(agents.find((item) => item.id === params.id) || null))
      .catch(() => setError("Unable to load agent."));
  }, [params.id]);

  async function onRun(event: FormEvent) {
    event.preventDefault();
    const token = localStorage.getItem("agentsphere_token");
    if (!token || !params.id) return;
    setError(null);
    try {
      const result = await runAgent(token, params.id, prompt);
      setRun(result as RunResult);
    } catch {
      setError("Execution failed.");
    }
  }

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-3xl">{agent?.name || "Agent"}</h1>
        <p className="mt-2 text-slate-600">{agent?.description}</p>
        {agent ? (
          <p className="mt-2 text-sm text-slate-500">
            Owner {agent.owner_id} · Tools: {agent.allowed_tools.join(", ") || "none"}
          </p>
        ) : null}
      </div>

      <form
        onSubmit={onRun}
        className="mb-6 space-y-3 rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel"
      >
        <label className="block text-sm">
          <span className="mb-1 block font-medium">Task prompt</span>
          <textarea
            className="min-h-28 w-full rounded-lg border border-[var(--border)] px-3 py-2"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
          />
        </label>
        <button type="submit" className="rounded-lg bg-ai px-4 py-2.5 text-sm font-semibold text-white">
          Execute agent
        </button>
      </form>

      {error ? <p className="mb-4 text-sm text-red-600">{error}</p> : null}

      {run ? (
        <section className="space-y-4 rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="text-lg font-semibold">Run timeline</h2>
            <span className="rounded-full bg-ai-soft px-3 py-1 text-xs font-medium text-ai">
              {run.status}
            </span>
            <span className="text-xs text-slate-500">{run.duration_ms} ms</span>
          </div>
          <p className="text-sm text-slate-700">{run.result_summary || run.error || "Awaiting output"}</p>
          <ol className="space-y-2">
            {(run.events || []).map((event, index) => (
              <li key={`${event.type}-${index}`} className="rounded-lg bg-slate-50 px-3 py-2 text-sm">
                <span className="font-medium">{event.type}</span>: {event.summary}
              </li>
            ))}
          </ol>
          {(run.sources || []).length > 0 ? (
            <div>
              <h3 className="mb-2 text-sm font-semibold">Sources</h3>
              <ul className="space-y-1 text-sm text-slate-600">
                {run.sources?.map((source) => (
                  <li key={source.citation}>
                    {source.label} — <code>{source.citation}</code>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
        </section>
      ) : null}
    </AppShell>
  );
}
