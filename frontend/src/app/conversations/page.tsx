"use client";

import { FormEvent, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { runWeeklyItHealth } from "@/lib/api";

export default function ConversationsPage() {
  const [prompt, setPrompt] = useState("Prepare the weekly IT health summary for management.");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      setError("Sign in required.");
      return;
    }
    setError(null);
    try {
      setResult(await runWeeklyItHealth(token, prompt));
    } catch {
      setError("Orchestration failed.");
    }
  }

  const events = (result?.events as Array<{ type: string; summary: string }>) || [];
  const sources = (result?.sources as Array<{ label: string; citation: string }>) || [];

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-3xl">Conversations</h1>
        <p className="mt-2 text-slate-600">
          Observable supervised run with tool/event timeline and citations — no hidden chain-of-thought.
        </p>
      </div>

      <form
        onSubmit={onSubmit}
        className="mb-6 space-y-3 rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel"
      >
        <textarea
          className="min-h-28 w-full rounded-lg border border-[var(--border)] px-3 py-2"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
        />
        <button type="submit" className="rounded-lg bg-ai px-4 py-2.5 text-sm font-semibold text-white">
          Run weekly IT health supervisor
        </button>
      </form>

      {error ? <p className="mb-4 text-sm text-red-600">{error}</p> : null}

      {result ? (
        <section className="space-y-4 rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel">
          <p className="text-sm font-medium">Status: {String(result.status)}</p>
          <pre className="whitespace-pre-wrap rounded-lg bg-slate-50 p-3 text-sm text-slate-700">
            {String(result.report || "")}
          </pre>
          <ol className="space-y-2">
            {events.map((event, index) => (
              <li key={`${event.type}-${index}`} className="rounded-lg bg-slate-50 px-3 py-2 text-sm">
                <span className="font-medium">{event.type}</span>: {event.summary}
              </li>
            ))}
          </ol>
          <ul className="space-y-1 text-sm text-slate-600">
            {sources.map((source) => (
              <li key={source.citation}>
                {source.label} — <code>{source.citation}</code>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </AppShell>
  );
}
