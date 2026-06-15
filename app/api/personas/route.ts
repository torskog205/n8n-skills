import { NextResponse } from "next/server";
import { getSession } from "@/lib/session";
import { createBrandProfile, listBrandProfiles } from "@/lib/repo";
import type { VisualStyleJson, VoiceJson } from "@/lib/types";

export async function GET() {
  const { orgId } = getSession();
  const profiles = await listBrandProfiles(orgId);
  return NextResponse.json({ profiles });
}

export async function POST(req: Request) {
  const { orgId } = getSession();
  const body = await req.json().catch(() => ({}));

  const name = String(body.name ?? "").trim();
  if (!name) {
    return NextResponse.json({ error: "name is required" }, { status: 400 });
  }

  const niche = body.niche ? String(body.niche).trim() : null;

  const voice_json: VoiceJson | null =
    body.tone || body.themes
      ? {
          tone: body.tone ? String(body.tone).trim() : undefined,
          themes: parseList(body.themes),
        }
      : null;

  const visual_style_json: VisualStyleJson | null =
    body.stylePreset || body.styleDescription || body.palette
      ? {
          preset: body.stylePreset ? String(body.stylePreset).trim() : undefined,
          description: body.styleDescription ? String(body.styleDescription).trim() : undefined,
          palette: parseList(body.palette),
        }
      : null;

  const profile = await createBrandProfile(orgId, { name, niche, voice_json, visual_style_json });
  return NextResponse.json({ profile }, { status: 201 });
}

function parseList(value: unknown): string[] | undefined {
  if (Array.isArray(value)) return value.map(String).map((s) => s.trim()).filter(Boolean);
  if (typeof value === "string") {
    const arr = value.split(",").map((s) => s.trim()).filter(Boolean);
    return arr.length ? arr : undefined;
  }
  return undefined;
}
