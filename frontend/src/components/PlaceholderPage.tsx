import { AppShell } from "@/components/AppShell";

export function PlaceholderPage({
  title,
  summary,
}: {
  title: string;
  summary: string;
}) {
  return (
    <AppShell>
      <h1 className="font-display text-3xl">{title}</h1>
      <p className="mt-3 max-w-2xl text-slate-600">{summary}</p>
      <div className="mt-8 rounded-2xl border border-dashed border-[var(--border)] bg-surface-elevated p-8 text-sm text-slate-500">
        This surface is scaffolded for the Dec 8–13 foundation window. Implementation continues on
        the develop branch with tracked objectives in TASKS.md.
      </div>
    </AppShell>
  );
}
