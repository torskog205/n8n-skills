/** Shared domain types. Mirrors schema.sql (the columns Phase 0 actually uses). */

export type ContentStatus =
  | "generating"
  | "draft"
  | "approved"
  | "scheduled"
  | "published"
  | "failed";

export type ContentType = "image" | "carousel" | "video";

export interface VoiceJson {
  tone?: string;
  themes?: string[];
  do?: string[];
  dont?: string[];
}

export interface VisualStyleJson {
  preset?: string;
  description?: string;
  palette?: string[];
}

export interface BrandProfile {
  id: string;
  org_id: string;
  name: string;
  niche: string | null;
  source_url: string | null;
  voice_json: VoiceJson | null;
  visual_style_json: VisualStyleJson | null;
  reference_asset_url: string | null;
  lora_model_id: string | null;
  status: string;
  created_at: string;
}

export interface ContentItem {
  id: string;
  org_id: string;
  brand_profile_id: string;
  type: ContentType;
  prompt_used: string | null;
  caption: string | null;
  asset_urls: string[] | null;
  status: ContentStatus;
  scheduled_for: string | null;
  published_at: string | null;
  platform: string | null;
  platform_post_id: string | null;
  created_at: string;
}

/** The Inngest event payload that triggers a generation job. */
export interface GenerateRequestedData {
  orgId: string;
  contentItemId: string;
  brandProfileId: string;
  jobId: string;
  /** "generate" creates a fresh image+caption; "regenerate" replaces the image only. */
  mode: "generate" | "regenerate";
}
