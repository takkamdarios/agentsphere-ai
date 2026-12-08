"use client";

import { FormEvent, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { KnowledgeHit, searchKnowledge } from "@/lib/api";

export default function KnowledgePage() {
  const [query, setQuery] = useState("ERP incident triage license renewal");
  const [hits, setHits] = useState<KnowledgeHit[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function onSearch(event: FormEvent) {
    event.preventDefault();
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      setError("Sign in required.");
      return;
    }
    setError(null);
    try {
      setHits(await searchKnowledge(token, query));
    } catch {
      setError("Search failed. Is the API running?");
    }
  }

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-3xl">Knowledge base</h1>
        <p className="mt-2 text-slate-600">
          Synthetic EuroTrans documentation with lexical retrieval and traceable citations.
        </p>
      </div>

      <form
        onSubmit={onSearch}
        className="mb-6 flex flex-col gap-3 rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel sm:flex-row"
      >
        <input
          className="flex-1 rounded-lg border border-[var(--border)] px-3 py-2"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label="Knowledge query"
        />
        <button type="submit" className="rounded-lg bg-ai px-4 py-2 text-sm font-semibold text-white">
          Search
        </button>
      </form>

      {error ? <p className="mb-4 text-sm text-red-600">{error}</p> : null}

      <ul className="space-y-3">
        {hits.map((hit) => (
          <li
            key={hit.doc_id}
            className="rounded-2xl border border-[var(--border)] bg-surface-elevated p-5 shadow-panel"
          >
            <p className="font-semibold">{hit.title}</p>
            <p className="mt-2 text-sm text-slate-600">{hit.excerpt}</p>
            <p className="mt-3 text-xs text-slate-500">
              <code>{hit.citation}</code> · {hit.path} · score {hit.score}
            </p>
          </li>
        ))}
      </ul>
    </AppShell>
  );
}
