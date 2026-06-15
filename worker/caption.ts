import Anthropic from "@anthropic-ai/sdk";
import OpenAI from "openai";
import { env, mockCaption } from "../lib/env";
import { buildCaptionPrompt } from "../lib/prompts";
import type { BrandProfile } from "../lib/types";

/**
 * Generate a caption for a post.
 *
 * Real path: Claude (anthropic) or GPT (openai), selected by CAPTION_PROVIDER.
 * Mock path: a templated caption assembled from the persona's voice/themes.
 */
export async function generateCaption(
  profile: BrandProfile,
  imagePrompt: string,
): Promise<string> {
  if (mockCaption) {
    return mockCaptionText(profile);
  }

  const prompt = buildCaptionPrompt(profile, imagePrompt);

  if (env.captionProvider === "openai") {
    const client = new OpenAI({ apiKey: env.openaiApiKey });
    const res = await client.chat.completions.create({
      model: env.openaiCaptionModel,
      messages: [{ role: "user", content: prompt }],
      max_tokens: 220,
    });
    return res.choices[0]?.message?.content?.trim() || mockCaptionText(profile);
  }

  // default: anthropic / Claude
  const client = new Anthropic({ apiKey: env.anthropicApiKey });
  const res = await client.messages.create({
    model: env.anthropicModel,
    max_tokens: 220,
    messages: [{ role: "user", content: prompt }],
  });
  const text = res.content
    .filter((b): b is Anthropic.TextBlock => b.type === "text")
    .map((b) => b.text)
    .join("")
    .trim();
  return text || mockCaptionText(profile);
}

function mockCaptionText(profile: BrandProfile): string {
  const niche = profile.niche ?? "your brand";
  const theme = profile.voice_json?.themes?.[0] ?? "what we love";
  const tone = profile.voice_json?.tone ?? "bold";
  const tagBase = (profile.niche ?? profile.name).replace(/[^a-z0-9]/gi, "");
  const hashtags = [tagBase, "AIPersona", "ContentStudio", "MadeWithAI"]
    .filter(Boolean)
    .map((t) => `#${t}`)
    .join(" ");
  return `${capitalize(theme)} — the ${tone} way. ${capitalize(niche)} that actually feels like you. ${hashtags}`;
}

function capitalize(s: string): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
}
