import { query, queryOne } from "./db";
import type {
  BrandProfile,
  ContentItem,
  ContentStatus,
  VisualStyleJson,
  VoiceJson,
} from "./types";

/**
 * Data access layer. EVERY function takes orgId and scopes its query to it —
 * the Phase 0 manual enforcement of the multi-tenancy rule that Phase 1 will
 * also enforce at the database layer via RLS.
 */

// --- brand_profiles ---------------------------------------------------------

export interface NewBrandProfile {
  name: string;
  niche?: string | null;
  voice_json?: VoiceJson | null;
  visual_style_json?: VisualStyleJson | null;
}

export async function createBrandProfile(
  orgId: string,
  input: NewBrandProfile,
): Promise<BrandProfile> {
  const row = await queryOne<BrandProfile>(
    `insert into brand_profiles (org_id, name, niche, voice_json, visual_style_json, status)
     values ($1, $2, $3, $4, $5, 'ready')
     returning *`,
    [
      orgId,
      input.name,
      input.niche ?? null,
      input.voice_json ? JSON.stringify(input.voice_json) : null,
      input.visual_style_json ? JSON.stringify(input.visual_style_json) : null,
    ],
  );
  return row!;
}

export async function listBrandProfiles(orgId: string): Promise<BrandProfile[]> {
  return query<BrandProfile>(
    `select * from brand_profiles where org_id = $1 order by created_at desc`,
    [orgId],
  );
}

export async function getBrandProfile(
  orgId: string,
  id: string,
): Promise<BrandProfile | null> {
  return queryOne<BrandProfile>(
    `select * from brand_profiles where org_id = $1 and id = $2`,
    [orgId, id],
  );
}

// --- content_items ----------------------------------------------------------

export async function createContentItem(
  orgId: string,
  brandProfileId: string,
  status: ContentStatus = "generating",
): Promise<ContentItem> {
  const row = await queryOne<ContentItem>(
    `insert into content_items (org_id, brand_profile_id, type, status)
     values ($1, $2, 'image', $3)
     returning *`,
    [orgId, brandProfileId, status],
  );
  return row!;
}

export async function getContentItem(
  orgId: string,
  id: string,
): Promise<ContentItem | null> {
  return queryOne<ContentItem>(
    `select * from content_items where org_id = $1 and id = $2`,
    [orgId, id],
  );
}

export async function listContentItems(orgId: string): Promise<ContentItem[]> {
  return query<ContentItem>(
    `select * from content_items where org_id = $1 order by created_at desc`,
    [orgId],
  );
}

export async function updateContentResult(
  orgId: string,
  id: string,
  patch: {
    prompt_used?: string;
    caption?: string;
    asset_urls?: string[];
    status?: ContentStatus;
  },
): Promise<ContentItem | null> {
  return queryOne<ContentItem>(
    `update content_items set
       prompt_used = coalesce($3, prompt_used),
       caption     = coalesce($4, caption),
       asset_urls  = coalesce($5, asset_urls),
       status      = coalesce($6, status)
     where org_id = $1 and id = $2
     returning *`,
    [
      orgId,
      id,
      patch.prompt_used ?? null,
      patch.caption ?? null,
      patch.asset_urls ? JSON.stringify(patch.asset_urls) : null,
      patch.status ?? null,
    ],
  );
}

export async function updateContentCaption(
  orgId: string,
  id: string,
  caption: string,
): Promise<ContentItem | null> {
  return queryOne<ContentItem>(
    `update content_items set caption = $3 where org_id = $1 and id = $2 returning *`,
    [orgId, id, caption],
  );
}

export async function setContentStatus(
  orgId: string,
  id: string,
  status: ContentStatus,
): Promise<void> {
  await query(`update content_items set status = $3 where org_id = $1 and id = $2`, [
    orgId,
    id,
    status,
  ]);
}

// --- generation_jobs --------------------------------------------------------

export async function createJob(
  orgId: string,
  brandProfileId: string,
  contentItemId: string,
): Promise<string> {
  const row = await queryOne<{ id: string }>(
    `insert into generation_jobs (org_id, brand_profile_id, content_item_id, status)
     values ($1, $2, $3, 'queued')
     returning id`,
    [orgId, brandProfileId, contentItemId],
  );
  return row!.id;
}

export async function setJobStatus(
  jobId: string,
  status: "queued" | "running" | "done" | "failed",
  error?: string,
): Promise<void> {
  await query(`update generation_jobs set status = $2, error = $3 where id = $1`, [
    jobId,
    status,
    error ?? null,
  ]);
}
