import Link from "next/link";
import { getSession } from "@/lib/session";
import { listBrandProfiles, listContentItems } from "@/lib/repo";
import { StatusBadge } from "@/components/StatusBadge";

export const dynamic = "force-dynamic";

export default async function LibraryPage() {
  const { orgId } = getSession();
  const [personas, items] = await Promise.all([
    listBrandProfiles(orgId),
    listContentItems(orgId),
  ]);

  const personaName = new Map(personas.map((p) => [p.id, p.name]));
  const grouped = personas
    .map((p) => ({
      persona: p,
      items: items.filter((i) => i.brand_profile_id === p.id),
    }))
    .filter((g) => g.items.length > 0);

  return (
    <div>
      <header className="mb-6">
        <h1 className="text-2xl font-semibold text-white">Library</h1>
        <p className="mt-1 text-sm text-slate-400">
          Every generated item, saved to your account and organized by persona.
        </p>
      </header>

      {items.length === 0 ? (
        <div className="card text-center text-slate-400">
          Nothing here yet.{" "}
          <Link href="/studio" className="text-brand-soft underline">
            Generate your first item
          </Link>
          .
        </div>
      ) : (
        <div className="space-y-8">
          {grouped.map(({ persona, items: group }) => (
            <section key={persona.id}>
              <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-400">
                {persona.name}{" "}
                <span className="text-slate-600">({group.length})</span>
              </h2>
              <div className="grid grid-cols-3 gap-4">
                {group.map((item) => {
                  const asset = item.asset_urls?.[0];
                  return (
                    <div key={item.id} className="card p-3">
                      <div className="flex aspect-square items-center justify-center overflow-hidden rounded-lg border border-ink-line bg-ink">
                        {asset ? (
                          // eslint-disable-next-line @next/next/no-img-element
                          <img src={asset} alt="" className="h-full w-full object-cover" />
                        ) : (
                          <div className="text-xs text-slate-500">
                            {item.status === "generating" ? "rendering…" : "no image"}
                          </div>
                        )}
                      </div>
                      <div className="mt-3 flex items-center justify-between">
                        <StatusBadge status={item.status} />
                        <span className="text-[10px] text-slate-600">
                          {personaName.get(item.brand_profile_id)}
                        </span>
                      </div>
                      {item.caption && (
                        <p className="mt-2 line-clamp-3 text-xs text-slate-400">{item.caption}</p>
                      )}
                    </div>
                  );
                })}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
