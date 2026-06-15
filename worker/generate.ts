import { getBrandProfile, getContentItem, setJobStatus, updateContentResult } from "../lib/repo";
import { buildImagePrompt } from "../lib/prompts";
import { generateImage } from "./image";
import { generateCaption } from "./caption";
import { uploadImage } from "./storage";

/**
 * The generation worker — the parameterized "content engine".
 *
 * Given a brand profile, it produces one image + caption, uploads the image,
 * and writes the result onto an existing content_items row. This is invoked by
 * the Inngest job (never inside an HTTP request) and is also directly callable
 * (see scripts/smoke-generate.ts) so the engine can be exercised in isolation.
 */
export interface GenerateArgs {
  orgId: string;
  brandProfileId: string;
  contentItemId: string;
  jobId?: string;
  /** "generate" => fresh image + caption. "regenerate" => new image, keep caption. */
  mode: "generate" | "regenerate";
}

export async function runGeneration(args: GenerateArgs): Promise<void> {
  const { orgId, brandProfileId, contentItemId, jobId, mode } = args;

  try {
    if (jobId) await setJobStatus(jobId, "running");

    const profile = await getBrandProfile(orgId, brandProfileId);
    if (!profile) throw new Error(`brand_profile ${brandProfileId} not found for org ${orgId}`);

    const existing = await getContentItem(orgId, contentItemId);
    if (!existing) throw new Error(`content_item ${contentItemId} not found for org ${orgId}`);

    // 1. Image
    const imagePrompt = buildImagePrompt(profile);
    const image = await generateImage(imagePrompt, profile);

    // 2. Upload (unique publicId per attempt so regenerate doesn't collide)
    const assetUrl = await uploadImage(image, `${contentItemId}-${Date.now()}`);

    // 3. Caption — only on initial generate; regenerate preserves an edited caption.
    let caption: string | undefined;
    if (mode === "generate" || !existing.caption) {
      caption = await generateCaption(profile, imagePrompt);
    }

    // 4. Persist result
    await updateContentResult(orgId, contentItemId, {
      prompt_used: imagePrompt,
      asset_urls: [assetUrl],
      caption,
      status: "draft",
    });

    if (jobId) await setJobStatus(jobId, "done");
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    await updateContentResult(orgId, contentItemId, { status: "failed" }).catch(() => {});
    if (jobId) await setJobStatus(jobId, "failed", message);
    throw err;
  }
}
