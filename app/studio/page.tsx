import { getSession } from "@/lib/session";
import { listBrandProfiles } from "@/lib/repo";
import { StudioClient } from "@/components/StudioClient";

export const dynamic = "force-dynamic";

export default async function StudioPage({
  searchParams,
}: {
  searchParams: { persona?: string };
}) {
  const { orgId } = getSession();
  const personas = await listBrandProfiles(orgId);

  return (
    <div>
      <header className="mb-6">
        <h1 className="text-2xl font-semibold text-white">Content Studio</h1>
        <p className="mt-1 text-sm text-slate-400">
          Generate an image + caption from a persona. Regenerate and edit, then find it in your
          library.
        </p>
      </header>
      <StudioClient
        personas={personas.map((p) => ({ id: p.id, name: p.name, niche: p.niche }))}
        initialPersonaId={searchParams.persona}
      />
    </div>
  );
}
