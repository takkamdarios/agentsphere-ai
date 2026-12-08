import Link from "next/link";
import { ArrowRight, Bot, ShieldCheck, Workflow } from "lucide-react";

export default function HomePage() {
  return (
    <div className="mx-auto flex min-h-screen max-w-6xl flex-col justify-center px-6 py-16">
      <div className="mb-10 inline-flex items-center gap-3">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-navy-950 text-white">
          <ShieldCheck className="h-6 w-6" aria-hidden />
        </div>
        <div>
          <p className="font-display text-3xl text-navy-950 dark:text-white">AgentSphere AI</p>
          <p className="text-sm text-slate-500">Enterprise agent orchestration for EuroTrans Group</p>
        </div>
      </div>

      <h1 className="max-w-3xl font-display text-4xl leading-tight text-navy-950 sm:text-5xl dark:text-white">
        Create, govern and run AI agents that keep IT work observable.
      </h1>
      <p className="mt-5 max-w-2xl text-lg text-slate-600 dark:text-slate-300">
        Application owners, support engineers and managers collaborate through supervised agents,
        MCP tools, source citations and human approvals — without hidden chain-of-thought.
      </p>

      <div className="mt-8 flex flex-wrap gap-3">
        <Link
          href="/login"
          className="inline-flex items-center gap-2 rounded-lg bg-ai px-5 py-3 text-sm font-semibold text-white"
        >
          Sign in to workspace
          <ArrowRight className="h-4 w-4" aria-hidden />
        </Link>
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 rounded-lg border border-[var(--border)] bg-surface-elevated px-5 py-3 text-sm font-semibold"
        >
          Open dashboard
        </Link>
      </div>

      <div className="mt-14 grid gap-4 sm:grid-cols-3">
        {[
          {
            icon: Bot,
            title: "Agent builder",
            text: "Configure instructions, tools, budgets and approval rules.",
          },
          {
            icon: Workflow,
            title: "Supervised workflows",
            text: "Delegate incident and application tasks with evidence trails.",
          },
          {
            icon: ShieldCheck,
            title: "Governed execution",
            text: "RBAC, audit logs and backend-enforced human approvals.",
          },
        ].map((item) => (
          <div
            key={item.title}
            className="rounded-2xl border border-[var(--border)] bg-surface-elevated/90 p-5 shadow-panel"
          >
            <item.icon className="mb-3 h-5 w-5 text-ai" aria-hidden />
            <h2 className="font-semibold">{item.title}</h2>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{item.text}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
