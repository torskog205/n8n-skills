import "./_env";
import { DEV_ORG_ID } from "../lib/session";
import {
  createBrandProfile,
  createContentItem,
  createJob,
  getContentItem,
  listBrandProfiles,
} from "../lib/repo";
import { runGeneration } from "../worker/generate";

/**
 * Exercise the generation engine end-to-end WITHOUT Next.js or Inngest:
 * ensure a persona exists, create a content item, run the worker, print result.
 * Proves the spine (persona → image + caption → saved content_item) in isolation.
 */
async function main() {
  const orgId = DEV_ORG_ID;

  let personas = await listBrandProfiles(orgId);
  let persona = personas[0];
  if (!persona) {
    persona = await createBrandProfile(orgId, {
      name: "Smoke Test Persona",
      niche: "artisan coffee roasters",
      voice_json: { tone: "warm, expert", themes: ["craft", "ritual", "morning"] },
      visual_style_json: { preset: "Editorial / magazine", palette: ["#3b2a20", "#d8c3a5"] },
    });
    console.log("✓ created persona", persona.name);
  } else {
    console.log("• using existing persona", persona.name);
  }

  const item = await createContentItem(orgId, persona.id, "generating");
  const jobId = await createJob(orgId, persona.id, item.id);
  console.log("• content_item", item.id, "queued");

  await runGeneration({
    orgId,
    brandProfileId: persona.id,
    contentItemId: item.id,
    jobId,
    mode: "generate",
  });

  const result = await getContentItem(orgId, item.id);
  console.log("\n=== RESULT ===");
  console.log("status :", result?.status);
  console.log("asset  :", result?.asset_urls?.[0]);
  console.log("caption:", result?.caption);

  if (result?.status !== "draft" || !result.asset_urls?.[0] || !result.caption) {
    throw new Error("smoke test failed: incomplete content_item");
  }
  console.log("\n✓ smoke test passed");
  process.exit(0);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
