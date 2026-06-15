import type { BrandProfile } from "./types";

/** Build the text/visual descriptors used to prompt image + caption models. */

export function personaSummary(p: BrandProfile): string {
  const parts: string[] = [`Brand persona "${p.name}"`];
  if (p.niche) parts.push(`in the ${p.niche} niche`);
  const voice = p.voice_json;
  if (voice?.tone) parts.push(`voice/tone: ${voice.tone}`);
  if (voice?.themes?.length) parts.push(`themes: ${voice.themes.join(", ")}`);
  return parts.join(". ");
}

export function buildImagePrompt(p: BrandProfile): string {
  const style = p.visual_style_json;
  const styleBits: string[] = [];
  if (style?.preset) styleBits.push(`${style.preset} style`);
  if (style?.description) styleBits.push(style.description);
  if (style?.palette?.length) styleBits.push(`palette: ${style.palette.join(", ")}`);

  const subject =
    p.niche?.trim() ||
    p.voice_json?.themes?.[0] ||
    "a striking on-brand hero scene";

  const visual = styleBits.length ? styleBits.join("; ") : "clean, modern, high-contrast";

  return [
    `A social-media-ready visual for the brand "${p.name}".`,
    `Subject: ${subject}.`,
    `Visual style: ${visual}.`,
    `Polished, professional, no text or watermarks, consistent brand identity.`,
  ].join(" ");
}

export function buildCaptionPrompt(p: BrandProfile, imagePrompt: string): string {
  const voice = p.voice_json;
  const guidance: string[] = [];
  if (voice?.tone) guidance.push(`Tone: ${voice.tone}.`);
  if (voice?.themes?.length) guidance.push(`Themes to lean on: ${voice.themes.join(", ")}.`);
  if (voice?.do?.length) guidance.push(`Do: ${voice.do.join("; ")}.`);
  if (voice?.dont?.length) guidance.push(`Avoid: ${voice.dont.join("; ")}.`);

  return [
    `You are the social media voice for the brand "${p.name}"${p.niche ? `, a ${p.niche} brand` : ""}.`,
    `Write ONE engaging Instagram caption (1-3 short sentences) for a post whose image is: ${imagePrompt}.`,
    guidance.join(" "),
    `End with 3-5 relevant hashtags. Return only the caption text, no preamble.`,
  ]
    .filter(Boolean)
    .join(" ");
}
