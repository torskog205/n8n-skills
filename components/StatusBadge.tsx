const STYLES: Record<string, string> = {
  generating: "bg-amber-500/15 text-amber-300",
  draft: "bg-slate-500/15 text-slate-300",
  approved: "bg-emerald-500/15 text-emerald-300",
  scheduled: "bg-sky-500/15 text-sky-300",
  published: "bg-brand/20 text-brand-soft",
  failed: "bg-rose-500/15 text-rose-300",
};

export function StatusBadge({ status }: { status: string }) {
  const cls = STYLES[status] ?? "bg-slate-500/15 text-slate-300";
  return <span className={`badge ${cls}`}>{status}</span>;
}
