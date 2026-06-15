"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const STYLE_PRESETS = [
  "Minimal & clean",
  "Bold & vibrant",
  "Editorial / magazine",
  "Cinematic & moody",
  "Playful & colorful",
  "Luxury / premium",
  "Custom (describe below)",
];

export function PersonaForm() {
  const router = useRouter();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [form, setForm] = useState({
    name: "",
    niche: "",
    tone: "",
    themes: "",
    stylePreset: STYLE_PRESETS[0],
    styleDescription: "",
    palette: "",
  });

  function update<K extends keyof typeof form>(key: K, value: string) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    if (!form.name.trim()) {
      setError("Please give your persona a name.");
      return;
    }
    setSubmitting(true);
    try {
      const res = await fetch("/api/personas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.error ?? "Failed to create persona");
      }
      const { profile } = await res.json();
      router.push(`/studio?persona=${profile.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="card space-y-5">
      <div>
        <label className="label">Name *</label>
        <input
          className="input"
          placeholder="e.g. Astrid — Nordic Skincare"
          value={form.name}
          onChange={(e) => update("name", e.target.value)}
        />
      </div>

      <div>
        <label className="label">Niche</label>
        <input
          className="input"
          placeholder="e.g. sustainable skincare for cold climates"
          value={form.niche}
          onChange={(e) => update("niche", e.target.value)}
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="label">Voice / tone</label>
          <input
            className="input"
            placeholder="e.g. warm, expert, calm"
            value={form.tone}
            onChange={(e) => update("tone", e.target.value)}
          />
        </div>
        <div>
          <label className="label">Themes (comma-separated)</label>
          <input
            className="input"
            placeholder="e.g. minimalism, ritual, nature"
            value={form.themes}
            onChange={(e) => update("themes", e.target.value)}
          />
        </div>
      </div>

      <div>
        <label className="label">Visual style preset</label>
        <select
          className="input"
          value={form.stylePreset}
          onChange={(e) => update("stylePreset", e.target.value)}
        >
          {STYLE_PRESETS.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label className="label">
          Describe your visual style{" "}
          <span className="text-slate-500">(free text — refines or overrides the preset)</span>
        </label>
        <textarea
          className="input min-h-[80px]"
          placeholder="e.g. soft natural light, muted earth tones, lots of negative space"
          value={form.styleDescription}
          onChange={(e) => update("styleDescription", e.target.value)}
        />
      </div>

      <div>
        <label className="label">Palette (optional, comma-separated colors)</label>
        <input
          className="input"
          placeholder="e.g. #1b2a1f, #c9b79c"
          value={form.palette}
          onChange={(e) => update("palette", e.target.value)}
        />
      </div>

      {error && <div className="text-sm text-rose-400">{error}</div>}

      <div className="flex items-center gap-3 pt-1">
        <button type="submit" className="btn-primary" disabled={submitting}>
          {submitting ? "Creating…" : "Create persona"}
        </button>
        <span className="text-xs text-slate-500">Saved as a brand_profiles row.</span>
      </div>
    </form>
  );
}
