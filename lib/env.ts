/**
 * Centralized environment access + capability detection.
 *
 * Phase 0 is designed to run end-to-end with zero external accounts. Each
 * external integration falls back to a local mock when its keys are absent
 * (or when USE_MOCK_GENERATION=true), so the full spine works on a clean
 * checkout. When real keys are present, the real services are used.
 */

export const env = {
  databaseUrl: process.env.DATABASE_URL ?? "",

  openaiApiKey: process.env.OPENAI_API_KEY ?? "",
  openaiImageModel: process.env.OPENAI_IMAGE_MODEL ?? "gpt-image-1",
  openaiCaptionModel: process.env.OPENAI_CAPTION_MODEL ?? "gpt-4o-mini",

  captionProvider: (process.env.CAPTION_PROVIDER ?? "anthropic").toLowerCase(),
  anthropicApiKey: process.env.ANTHROPIC_API_KEY ?? "",
  anthropicModel: process.env.ANTHROPIC_MODEL ?? "claude-sonnet-4-6",

  cloudinaryCloudName: process.env.CLOUDINARY_CLOUD_NAME ?? "",
  cloudinaryApiKey: process.env.CLOUDINARY_API_KEY ?? "",
  cloudinaryApiSecret: process.env.CLOUDINARY_API_SECRET ?? "",

  appUrl: process.env.APP_URL ?? "http://localhost:3000",
};

const forceMock = (process.env.USE_MOCK_GENERATION ?? "").toLowerCase() === "true";

/** True when image generation should use the local SVG placeholder. */
export const mockImage = forceMock || !env.openaiApiKey;

/** True when captions should be generated locally from a template. */
export const mockCaption =
  forceMock ||
  (env.captionProvider === "anthropic" && !env.anthropicApiKey) ||
  (env.captionProvider === "openai" && !env.openaiApiKey);

/** True when uploads should be saved to /public/generated instead of Cloudinary. */
export const mockStorage =
  forceMock ||
  !env.cloudinaryApiKey ||
  !env.cloudinaryApiSecret ||
  !env.cloudinaryCloudName;
