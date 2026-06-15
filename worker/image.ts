import OpenAI from "openai";
import { env, mockImage } from "../lib/env";
import type { BrandProfile } from "../lib/types";

export interface GeneratedImage {
  buffer: Buffer;
  ext: string;
  contentType: string;
}

/**
 * Generate one image for the given prompt.
 *
 * Real path: OpenAI image generation (gpt-image-1 / DALL·E).
 * Mock path: a locally rendered SVG placeholder, seeded so that a regenerate
 * produces a visibly different image. This keeps the spine fully runnable
 * without an OpenAI account.
 */
export async function generateImage(
  prompt: string,
  profile: BrandProfile,
  seed = Date.now(),
): Promise<GeneratedImage> {
  if (mockImage) {
    return mockSvg(prompt, profile, seed);
  }

  const client = new OpenAI({ apiKey: env.openaiApiKey });
  const res = await client.images.generate({
    model: env.openaiImageModel,
    prompt,
    n: 1,
    size: "1024x1024",
  });

  const datum = res.data?.[0];
  if (datum?.b64_json) {
    return { buffer: Buffer.from(datum.b64_json, "base64"), ext: "png", contentType: "image/png" };
  }
  if (datum?.url) {
    const r = await fetch(datum.url);
    const buf = Buffer.from(await r.arrayBuffer());
    return { buffer: buf, ext: "png", contentType: "image/png" };
  }
  throw new Error("OpenAI image generation returned no image data");
}

// --- mock renderer ----------------------------------------------------------

function mockSvg(prompt: string, profile: BrandProfile, seed: number): GeneratedImage {
  const [c1, c2] = paletteFromSeed(profile, seed);
  const title = escapeXml(profile.name);
  const subtitle = escapeXml(profile.niche ?? "AI Persona Studio");
  const tag = escapeXml(truncate(prompt, 90));

  const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="${c1}"/>
      <stop offset="100%" stop-color="${c2}"/>
    </linearGradient>
  </defs>
  <rect width="1024" height="1024" fill="url(#g)"/>
  <circle cx="${256 + (seed % 512)}" cy="340" r="180" fill="#ffffff" opacity="0.10"/>
  <circle cx="760" cy="${620 + (seed % 200)}" r="120" fill="#000000" opacity="0.08"/>
  <text x="512" y="470" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="92" font-weight="700" fill="#ffffff">${title}</text>
  <text x="512" y="540" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="40" fill="#ffffff" opacity="0.9">${subtitle}</text>
  <text x="512" y="980" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="22" fill="#ffffff" opacity="0.7">${tag}</text>
</svg>`;

  return { buffer: Buffer.from(svg, "utf-8"), ext: "svg", contentType: "image/svg+xml" };
}

function paletteFromSeed(profile: BrandProfile, seed: number): [string, string] {
  const fromStyle = profile.visual_style_json?.palette;
  if (fromStyle && fromStyle.length >= 2) return [fromStyle[0], fromStyle[1]];
  const h1 = (seed * 47) % 360;
  const h2 = (h1 + 60 + (seed % 120)) % 360;
  return [`hsl(${h1} 70% 55%)`, `hsl(${h2} 70% 35%)`];
}

function truncate(s: string, n: number): string {
  return s.length > n ? `${s.slice(0, n - 1)}…` : s;
}

function escapeXml(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}
