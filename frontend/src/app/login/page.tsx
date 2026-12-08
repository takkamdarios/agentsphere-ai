"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldCheck } from "lucide-react";
import { login } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("manager@eurotrans.example");
  const [password, setPassword] = useState("ChangeMeUser123!");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const token = await login(email, password);
      localStorage.setItem("agentsphere_token", token);
      router.push("/dashboard");
    } catch {
      setError("Authentication failed. Check credentials or API availability.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-6">
      <div className="mb-8 flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-950 text-white">
          <ShieldCheck className="h-5 w-5" aria-hidden />
        </div>
        <div>
          <h1 className="font-display text-2xl">Sign in</h1>
          <p className="text-sm text-slate-500">AgentSphere AI · EuroTrans Group</p>
        </div>
      </div>

      <form
        onSubmit={onSubmit}
        className="space-y-4 rounded-2xl border border-[var(--border)] bg-surface-elevated p-6 shadow-panel"
      >
        <label className="block text-sm">
          <span className="mb-1 block font-medium">Work email</span>
          <input
            className="w-full rounded-lg border border-[var(--border)] bg-white px-3 py-2 dark:bg-navy-900"
            type="email"
            autoComplete="username"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium">Password</span>
          <input
            className="w-full rounded-lg border border-[var(--border)] bg-white px-3 py-2 dark:bg-navy-900"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>
        {error ? (
          <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700" role="alert">
            {error}
          </p>
        ) : null}
        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-lg bg-ai px-4 py-2.5 text-sm font-semibold text-white disabled:opacity-60"
        >
          {loading ? "Signing in…" : "Sign in"}
        </button>
        <p className="text-xs text-slate-500">
          Demo accounts are seeded locally. Passwords live only in your `.env` — never in Git.
        </p>
      </form>
    </div>
  );
}
