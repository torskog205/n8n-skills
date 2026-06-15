"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV = [
  { href: "/", label: "Dashboard", icon: "▢" },
  { href: "/personas", label: "Personas", icon: "◐" },
  { href: "/studio", label: "Content Studio", icon: "✦" },
  { href: "/library", label: "Library", icon: "▤" },
];

export function Sidebar({ email }: { email: string }) {
  const pathname = usePathname();

  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-ink-line bg-ink-soft p-4">
      <div className="px-2 py-3">
        <div className="text-lg font-semibold text-white">Persona Studio</div>
        <div className="text-xs text-slate-500">Phase 0 · The Spine</div>
      </div>

      <nav className="mt-4 flex flex-col gap-1">
        {NAV.map((item) => {
          const active =
            item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                active
                  ? "bg-brand/15 text-white"
                  : "text-slate-400 hover:bg-ink-line hover:text-slate-200"
              }`}
            >
              <span className="w-4 text-center text-brand-soft">{item.icon}</span>
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto rounded-lg border border-ink-line p-3">
        <div className="text-xs text-slate-500">Signed in as</div>
        <div className="truncate text-sm text-slate-300">{email}</div>
        <div className="mt-1 text-[10px] uppercase tracking-wide text-amber-500/80">
          stubbed dev session
        </div>
      </div>
    </aside>
  );
}
