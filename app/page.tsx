import Link from "next/link";
import { getSession } from "@/lib/session";
import { listBrandProfiles, listContentItems } from "@/lib/repo";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  const { orgId } = getSession();
  const [personas, items] = await Promise.all([
    listBrandProfiles(orgId),
    listContentItems(orgId),
  ]);

  const ready = items.filter((i) => i.status !== "generating" && i.status !== "failed").length;

  const stats = [
    { label: "Personas", value: personas.length, href: "/personas" },
    { label: "Content items", value: items.length, href: "/library" },
    { label: "Ready", value: ready, href: "/library" },
  ];

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-semibold text-white">Dashboard</h1>
        <p className="mt-1 text-sm text-slate-400">
          Build a persona, generate visual content, and keep it in your library.
        </p>
      </header>

      <div className="grid grid-cols-3 gap-4">
        {stats.map((s) => (
          <Link key={s.label} href={s.href} className="card hover:border-brand/50">
            <div className="text-3xl font-semibold text-white">{s.value}</div>
            <div className="mt-1 text-sm text-slate-400">{s.label}</div>
          </Link>
        ))}
      </div>

      <div className="mt-8 grid grid-cols-2 gap-4">
        <Link href="/personas/new" className="card hover:border-brand/50">
          <div className="text-lg font-medium text-white">① Build a persona →</div>
          <p className="mt-1 text-sm text-slate-400">
            Name, niche, voice, and visual style. Saved as a reusable brand profile.
          </p>
        </Link>
        <Link href="/studio" className="card hover:border-brand/50">
          <div className="text-lg font-medium text-white">② Generate content →</div>
          <p className="mt-1 text-sm text-slate-400">
            Pick a persona and generate an image + caption. Regenerate and edit freely.
          </p>
        </Link>
      </div>
    </div>
  );
}
