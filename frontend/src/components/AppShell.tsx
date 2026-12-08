"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Bot,
  LayoutDashboard,
  ShieldCheck,
  Store,
  Workflow,
  MessageSquare,
  Settings,
  BookOpen,
  Plug,
  ClipboardCheck,
} from "lucide-react";

const NAV = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/marketplace", label: "Marketplace", icon: Store },
  { href: "/builder", label: "Agent Builder", icon: Bot },
  { href: "/workflows", label: "Workflows", icon: Workflow },
  { href: "/conversations", label: "Conversations", icon: MessageSquare },
  { href: "/approvals", label: "Approvals", icon: ClipboardCheck },
  { href: "/knowledge", label: "Knowledge", icon: BookOpen },
  { href: "/integrations", label: "Integrations", icon: Plug },
  { href: "/admin", label: "Administration", icon: Settings },
];

export function AppShell({
  children,
  userName,
}: {
  children: React.ReactNode;
  userName?: string;
}) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[260px_1fr]">
      <aside className="bg-navy-950 text-slate-100">
        <div className="flex items-center gap-3 border-b border-white/10 px-5 py-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-ai text-white">
            <ShieldCheck className="h-5 w-5" aria-hidden />
          </div>
          <div>
            <p className="font-display text-lg leading-tight">AgentSphere</p>
            <p className="text-xs text-slate-400">EuroTrans Group</p>
          </div>
        </div>
        <nav className="space-y-1 p-3" aria-label="Primary">
          {NAV.map((item) => {
            const active = pathname.startsWith(item.href);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                  active
                    ? "bg-white/10 text-white"
                    : "text-slate-300 hover:bg-white/5 hover:text-white"
                }`}
              >
                <Icon className="h-4 w-4" aria-hidden />
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="mt-auto border-t border-white/10 px-5 py-4 text-xs text-slate-400">
          Signed in as {userName || "operator"}
        </div>
      </aside>
      <main className="min-h-screen px-4 py-6 sm:px-8">{children}</main>
    </div>
  );
}
