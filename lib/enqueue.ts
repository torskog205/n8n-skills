import { inngest } from "../inngest/client";
import { createContentItem, createJob, getContentItem, setContentStatus } from "./repo";
import type { ContentItem } from "./types";

/**
 * Enqueue generation work. These helpers create the DB rows and emit the
 * Inngest event, then return immediately — the heavy work happens in the job.
 */

export async function enqueueGeneration(
  orgId: string,
  brandProfileId: string,
): Promise<ContentItem> {
  const item = await createContentItem(orgId, brandProfileId, "generating");
  const jobId = await createJob(orgId, brandProfileId, item.id);

  await inngest.send({
    name: "content/generate.requested",
    data: { orgId, brandProfileId, contentItemId: item.id, jobId, mode: "generate" },
  });

  return item;
}

export async function enqueueRegeneration(
  orgId: string,
  contentItemId: string,
): Promise<ContentItem | null> {
  const item = await getContentItem(orgId, contentItemId);
  if (!item) return null;

  await setContentStatus(orgId, contentItemId, "generating");
  const jobId = await createJob(orgId, item.brand_profile_id, contentItemId);

  await inngest.send({
    name: "content/generate.requested",
    data: {
      orgId,
      brandProfileId: item.brand_profile_id,
      contentItemId,
      jobId,
      mode: "regenerate",
    },
  });

  return { ...item, status: "generating" };
}
