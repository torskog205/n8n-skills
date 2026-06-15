-- ============================================================================
-- AI Persona Studio — database schema
-- ============================================================================
-- Every table carries org_id. The non-negotiable rule of multi-tenant SaaS:
-- no query ever runs without scoping to the current org.
--
-- Phase 0: the schema is created as below with a single stubbed dev org/user.
-- Row-Level Security is intentionally DEFERRED to Phase 1 (see the commented
-- block at the bottom), when real auth replaces the Phase 0 session stub.
-- ============================================================================

create extension if not exists "pgcrypto";  -- for gen_random_uuid()

create table if not exists organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  plan text not null default 'free',          -- free | starter | pro
  stripe_customer_id text,
  created_at timestamptz default now()
);

create table if not exists users (
  id uuid primary key,                          -- = auth user id (Supabase, Phase 1)
  org_id uuid not null references organizations(id),
  email text not null,
  role text not null default 'owner'
);

create table if not exists brand_profiles (     -- the persona (multi-tenant characterBible)
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  name text not null,
  niche text,
  source_url text,                              -- for URL onboarding (Phase 2)
  voice_json jsonb,                             -- tone, themes, do/don't
  visual_style_json jsonb,                      -- style preset, palette, descriptors
  reference_asset_url text,
  lora_model_id text,                           -- per-persona visual identity (Phase 4)
  status text not null default 'draft',
  created_at timestamptz default now()
);

create table if not exists content_items (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  brand_profile_id uuid not null references brand_profiles(id),
  type text not null,                           -- image | carousel | video
  prompt_used text,
  caption text,
  asset_urls jsonb,                             -- one or many (carousel/variations)
  -- status: generating | draft | approved | scheduled | published | failed
  status text not null default 'draft',
  scheduled_for timestamptz,
  published_at timestamptz,
  platform text,                                -- instagram | tiktok (Phase 3)
  platform_post_id text,
  created_at timestamptz default now()
);

create table if not exists connected_accounts ( -- Phase 3
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  platform text not null,
  access_token text not null,
  refresh_token text,
  expires_at timestamptz,
  platform_user_id text
);

create table if not exists generation_jobs (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  brand_profile_id uuid references brand_profiles(id),
  content_item_id uuid references content_items(id),
  status text not null default 'queued',        -- queued | running | done | failed
  cost_tokens int default 0,
  error text,
  created_at timestamptz default now()
);

create table if not exists usage_counters (     -- enforce plan limits (Phase 1)
  org_id uuid not null references organizations(id),
  period text not null,                         -- 'YYYY-MM'
  items_generated int default 0,
  items_published int default 0,
  primary key (org_id, period)
);

create index if not exists idx_brand_profiles_org on brand_profiles(org_id);
create index if not exists idx_content_items_org on content_items(org_id);
create index if not exists idx_content_items_profile on content_items(brand_profile_id);
create index if not exists idx_generation_jobs_org on generation_jobs(org_id);

-- ============================================================================
-- PHASE 1 — Row-Level Security (DEFERRED — do NOT enable in Phase 0).
-- In Phase 0 a single stubbed org owns all rows and there is no auth context,
-- so enabling RLS now would block the dev session. Phase 1 will:
--   1. enable RLS on every table, and
--   2. add policies of the form:  using (org_id = auth_org_id())
-- ----------------------------------------------------------------------------
-- alter table organizations    enable row level security;
-- alter table users            enable row level security;
-- alter table brand_profiles   enable row level security;
-- alter table content_items    enable row level security;
-- alter table connected_accounts enable row level security;
-- alter table generation_jobs  enable row level security;
-- alter table usage_counters   enable row level security;
-- ============================================================================
