"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { StatusBadge } from "@/components/StatusBadge";

interface Persona {
  id: string;
  name: string;
  niche: string | null;
}

interface ContentItem {
  id: string;
  brand_profile_id: string;
  caption: string | null;
  asset_urls: string[] | null;
  status: string;
}

export function StudioClient({
  personas,
  initialPersonaId,
}: {
  personas: Persona[];
  initialPersonaId?: string;
}) {
  const [personaId, setPersonaId] = useState(initialPersonaId ?? personas[0]?.id ?? "");
  const [item, setItem] = useState<ContentItem | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [caption, setCaption] = useState("");
  const [savingCaption, setSavingCaption] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  // Poll the current item while it is generating.
  const pollUntilReady = useCallback(
    (id: string) => {
      stopPolling();
      pollRef.current = setInterval(async () => {
        const res = await fetch(`/api/content/${id}`, { cache: "no-store" });
        if (!res.ok) return;
        const { item: fresh } = (await res.json()) as { item: ContentItem };
        setItem(fresh);
        if (fresh.status !== "generating") {
          stopPolling();
          setBusy(false);
          setCaption(fresh.caption ?? "");
        }
      }, 1500);
    },
    [stopPolling],
  );

  useEffect(() => () => stopPolling(), [stopPolling]);

  async function generate() {
    if (!personaId) return;
    setError(null);
    setBusy(true);
    setItem(null);
    setCaption("");
    try {
      const res = await fetch("/api/content/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ brandProfileId: personaId }),
      });
      if (!res.ok) throw new Error((await res.json()).error ?? "Generate failed");
      const { item: created } = (await res.json()) as { item: ContentItem };
      setItem(created);
      pollUntilReady(created.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Generate failed");
      setBusy(false);
    }
  }

  async function regenerate() {
    if (!item) return;
    setError(null);
    setBusy(true);
    try {
      const res = await fetch(`/api/content/${item.id}/regenerate`, { method: "POST" });
      if (!res.ok) throw new Error((await res.json()).error ?? "Regenerate failed");
      const { item: updated } = (await res.json()) as { item: ContentItem };
      setItem(updated);
      pollUntilReady(updated.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Regenerate failed");
      setBusy(false);
    }
  }

  async function saveCaption() {
    if (!item) return;
    setSavingCaption(true);
    try {
      const res = await fetch(`/api/content/${item.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ caption }),
      });
      if (!res.ok) throw new Error((await res.json()).error ?? "Save failed");
      const { item: updated } = (await res.json()) as { item: ContentItem };
      setItem(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Save failed");
    } finally {
      setSavingCaption(false);
    }
  }

  if (personas.length === 0) {
    return (
      <div className="card text-slate-400">
        You need a persona first.{" "}
        <a href="/personas/new" className="text-brand-soft underline">
          Build one →
        </a>
      </div>
    );
  }

  const asset = item?.asset_urls?.[0];
  const generating = item?.status === "generating" || busy;

  return (
    <div className="space-y-6">
      <div className="card flex flex-wrap items-end gap-4">
        <div className="min-w-[240px] flex-1">
          <label className="label">Persona</label>
          <select
            className="input"
            value={personaId}
            onChange={(e) => setPersonaId(e.target.value)}
          >
            {personas.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
                {p.niche ? ` — ${p.niche}` : ""}
              </option>
            ))}
          </select>
        </div>
        <button className="btn-primary" onClick={generate} disabled={generating}>
          {generating ? "Generating…" : "✦ Generate"}
        </button>
      </div>

      {error && <div className="text-sm text-rose-400">{error}</div>}

      {item && (
        <div className="card">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-medium text-white">Result</h2>
            <StatusBadge status={item.status} />
          </div>

          <div className="grid grid-cols-2 gap-6">
            <div>
              <div className="flex aspect-square items-center justify-center overflow-hidden rounded-lg border border-ink-line bg-ink">
                {generating ? (
                  <div className="animate-pulse text-sm text-slate-500">Rendering image…</div>
                ) : asset ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={asset} alt="Generated content" className="h-full w-full object-cover" />
                ) : (
                  <div className="text-sm text-slate-500">No image</div>
                )}
              </div>
              <button
                className="btn-ghost mt-3 w-full"
                onClick={regenerate}
                disabled={generating}
              >
                ↻ Regenerate image
              </button>
            </div>

            <div className="flex flex-col">
              <label className="label">Caption</label>
              <textarea
                className="input min-h-[160px] flex-1"
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                disabled={generating}
                placeholder={generating ? "Writing caption…" : ""}
              />
              <div className="mt-3 flex items-center gap-3">
                <button
                  className="btn-primary"
                  onClick={saveCaption}
                  disabled={generating || savingCaption || caption === (item.caption ?? "")}
                >
                  {savingCaption ? "Saving…" : "Save caption"}
                </button>
                <a href="/library" className="text-xs text-slate-500 hover:text-slate-300">
                  View in library →
                </a>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
