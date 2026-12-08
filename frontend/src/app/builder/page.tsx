"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { createAgent } from "@/lib/api";

export default function BuilderPage() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [instructions, setInstructions] = useState(
    "Classify the request, call only allowed tools, cite sources, and request approval for write actions.",
  );
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    const token = localStorage.getItem("agentsphere_token");
    if (!token) {
      setError("Sign in required (creator role or higher).");
      return;
    }
    setSaving(true);
    setError(null);
    try {
      const agent = await createAgent(token, { name, description, instructions });
      router.push(`/agents/${agent.id}`);
    } catch {
      setError("Could not save agent. Check role permissions and API health.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-8">
        <h1 className="font-display text-3xl">Agent builder</h1>
        <p className="mt-2 text-slate-600">
          Define responsibilities, model provider, tools and approval rules before execution.
        </p>
      </div>

      <form
        onSubmit={onSubmit}
        className="max-w-3xl space-y-4 rounded-2xl border border-[var(--border)] bg-surface-elevated p-6 shadow-panel"
      >
        <label className="block text-sm">
          <span className="mb-1 block font-medium">Name</span>
          <input
            className="w-full rounded-lg border border-[var(--border)] px-3 py-2"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            minLength={2}
          />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium">Description</span>
          <textarea
            className="min-h-24 w-full rounded-lg border border-[var(--border)] px-3 py-2"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium">Instructions</span>
          <textarea
            className="min-h-36 w-full rounded-lg border border-[var(--border)] px-3 py-2"
            value={instructions}
            onChange={(e) => setInstructions(e.target.value)}
            required
          />
        </label>
        <div className="rounded-xl bg-ai-soft/60 px-4 py-3 text-sm text-slate-700">
          Default tools: <code>get_open_incidents</code>, <code>search_knowledge_base</code>. Provider
          defaults to deterministic mock until a live key is configured.
        </div>
        {error ? (
          <p className="text-sm text-red-600" role="alert">
            {error}
          </p>
        ) : null}
        <button
          type="submit"
          disabled={saving}
          className="rounded-lg bg-ai px-4 py-2.5 text-sm font-semibold text-white disabled:opacity-60"
        >
          {saving ? "Saving…" : "Save agent"}
        </button>
      </form>
    </AppShell>
  );
}
