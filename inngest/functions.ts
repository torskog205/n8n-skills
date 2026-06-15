import { inngest } from "./client";
import { runGeneration } from "../worker/generate";

/**
 * The generation job. Listens for content/generate.requested and runs the
 * worker. Generation NEVER runs inside an HTTP request — the API route only
 * enqueues this event and returns immediately.
 *
 * Inngest gives us durable retries; concurrency is capped so a burst of
 * requests can't overwhelm the (single, Phase 0) worker.
 */
export const generateContent = inngest.createFunction(
  {
    id: "generate-content",
    name: "Generate content item",
    retries: 2,
    concurrency: { limit: 2 },
  },
  { event: "content/generate.requested" },
  async ({ event, step }) => {
    const { orgId, brandProfileId, contentItemId, jobId, mode } = event.data;

    await step.run("run-generation", () =>
      runGeneration({ orgId, brandProfileId, contentItemId, jobId, mode }),
    );

    return { contentItemId, status: "done" };
  },
);

export const functions = [generateContent];
