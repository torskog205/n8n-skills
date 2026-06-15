import Link from "next/link";
import { getSession } from "@/lib/session";
import { listBrandProfiles } from "@/lib/repo";

export const dynamic = "force-dynamic";

export default async function PersonasPage() {
  const { orgId } = getSession();
  const personas = await listBrandProfiles(orgId);

  return (
    <div>
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">Personas</h1>
          <p className="mt-1 text-sm text-slate-400">Your reusable AI brand profiles.</p>
        </div>
        <Link href="/personas/new" className="btn-primary">
          + New persona
        </Link>
      </header>

      {personas.length === 0 ? (
        <div className="card text-center text-slate-400">
          No personas yet.{" "}
          <Link href="/personas/new" className="text-brand-soft underline">
            Build your first one
          </Link>
          .
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4">
          {personas.map((p) => (
            <div key={p.id} className="card">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-medium text-white">{p.name}</h2>
                <span className="text-xs text-slate-500">{p.status}</span>
              </div>
              {p.niche && <div className="mt-1 text-sm text-slate-400">{p.niche}</div>}
              {p.voice_json?.tone && (
                <div className="mt-3 text-xs text-slate-500">
                  Voice: <span className="text-slate-300">{p.voice_json.tone}</span>
                </div>
              )}
              {p.visual_style_json?.preset && (
                <div className="mt-1 text-xs text-slate-500">
                  Style: <span className="text-slate-300">{p.visual_style_json.preset}</span>
                </div>
              )}
              <div className="mt-4">
                <Link href={`/studio?persona=${p.id}`} className="btn-ghost text-xs">
                  Generate content →
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
