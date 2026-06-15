# AI Persona Studio — Complete Build Roadmap (Dry Build)

This is the **dry build**: the entire product fully specified so Claude Code can execute it phase by phase. Nothing here is throwaway — drop this file and the `CLAUDE.md` below into a fresh repo, open Claude Code, and run the phases in order. Each phase has a ready-to-paste prompt and a clear "done when" so you always know when to move on.

---

## How to use this doc

1. Create an empty repo and put **this file** + the **CLAUDE.md** (from §5) at the root.
2. Open Claude Code in that folder (`claude`).
3. Run the phases **in order**. Paste each phase's prompt, let Claude Code build, verify against "Done when," then move on.
4. **Start Phase 3's external app review the moment Phase 1 is shippable** — it's the slowest dependency and it runs on someone else's clock (see §11).
5. You can charge real customers after **Phase 1** (deliver content for them to download/post). You don't have to wait for publishing.

---

## 1. The product (creation studio)

A clean, self-serve website where a business **builds an AI brand persona and creates visual content** — and keeps it all in their account.

Core loops the product must deliver:

- **Persona Builder** — a guided interface: name, niche, voice/tone, visual style (presets or describe your own), optional reference image. Saved as a reusable persona. Edit anytime; create more (plan-gated).
- **Content Studio** — from a persona, generate visual posts, carousels, short video, and captions. The user can regenerate, pick from variations, tweak the prompt/style, edit captions, and **add more items**. This is the "complete commercial creation tool."
- **Library** — every item is **saved to the account**, organized by persona, with a status (draft → approved → scheduled → published). Persistent across sessions.
- **Approve & ship** — approve items, then **export/download** (early) or **publish** to connected socials (Phase 3).

**The wedge:** visual-first with consistent character identity (Flux + per-persona LoRA) and video — the layer Native and the text-post crowd are weakest at. Don't drift into "generic caption generator."

---

## 2. Tech stack (lean) + scaling

```
Web + API:     Next.js (App Router) on Vercel — one repo, React UI + API routes
Database:      Postgres via Supabase — Auth + Postgres + Row-Level Security + storage in one
Auth:          Supabase Auth — RLS ties every query to the logged-in org automatically
Background:    Inngest — durable multi-step jobs (research → generate → store), retries built in
Heavy compute: ONE small worker on Railway/Render/Fly for Flux + FFmpeg
               (NOT Vercel serverless — generation runs too long for serverless limits)
Engine:        your existing Node persona pipeline, extracted into the worker as a service
Media/CDN:     Cloudinary (already configured: dlb3xxeid)
Payments:      Stripe (Checkout + Billing + webhooks)
Social:        Meta Graph API (Instagram) + TikTok Content Posting API — both need app review
Errors/logs:   Sentry
```

**Start small, scale only when triggered** (your "small server, scale if space required"):

- **Worker** — start with one small instance. Scale up / add a second worker only when the Inngest job queue backs up (jobs waiting > a minute or two consistently).
- **Storage** — Cloudinary handles all media; its free/cheap tiers go a long way. Bump the plan only when media volume crosses the tier limit.
- **Postgres** — Supabase free/pro is plenty until you have real row counts or connection pressure; upgrade on connection limits, not before.
- **Vercel** — hobby → pro when you need more build minutes or team features.

Rule of thumb: don't pre-pay for scale. Every upgrade should be triggered by a real metric, not a guess.

---

## 3. Repo structure

```
/                     ← this roadmap + CLAUDE.md live here
/app                  ← Next.js (App Router): UI + API routes
  /app/(marketing)    ← landing page
  /app/(dashboard)    ← authed studio: personas, studio, library, settings, billing
  /app/api            ← route handlers (Stripe webhooks, generation triggers, OAuth callbacks)
/worker               ← the generation service (Flux, FFmpeg, captions, Cloudinary upload)
/lib                  ← shared: db client, types, plan limits, prompt builders
/inngest              ← background job/function definitions
schema.sql            ← database schema (§4)
.env.example          ← every required secret, names only
```

Keep it a **single repo** for solo speed. The worker is a separate deployable but lives in the same repo.

---

## 4. Data model (`schema.sql`)

Every table carries `org_id`. **The non-negotiable rule: no query runs without scoping to the current org.** Enforce it with Postgres Row-Level Security so an app-code bug can't leak one customer's data to another.

```sql
create table organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  plan text not null default 'free',          -- free | starter | pro
  stripe_customer_id text,
  created_at timestamptz default now()
);

create table users (
  id uuid primary key,                          -- = Supabase auth user id
  org_id uuid not null references organizations(id),
  email text not null,
  role text not null default 'owner'
);

create table brand_profiles (                   -- the persona (multi-tenant characterBible)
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

create table content_items (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  brand_profile_id uuid not null references brand_profiles(id),
  type text not null,                           -- image | carousel | video
  prompt_used text,
  caption text,
  asset_urls jsonb,                             -- one or many (carousel/variations)
  status text not null default 'draft',         -- draft | approved | scheduled | published | failed
  scheduled_for timestamptz,
  published_at timestamptz,
  platform text,                                -- instagram | tiktok (Phase 3)
  platform_post_id text,
  created_at timestamptz default now()
);

create table connected_accounts (              -- Phase 3
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  platform text not null,
  access_token text not null,
  refresh_token text,
  expires_at timestamptz,
  platform_user_id text
);

create table generation_jobs (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references organizations(id),
  brand_profile_id uuid references brand_profiles(id),
  status text not null default 'queued',         -- queued | running | done | failed
  cost_tokens int default 0,
  error text,
  created_at timestamptz default now()
);

create table usage_counters (                   -- enforce plan limits
  org_id uuid not null references organizations(id),
  period text not null,                          -- 'YYYY-MM'
  items_generated int default 0,
  items_published int default 0,
  primary key (org_id, period)
);

-- Enable RLS on every table and add policies scoping rows to the caller's org_id.
```

---

## 5. CLAUDE.md (paste this into the repo root)

```markdown
# CLAUDE.md — AI Persona Studio

## What we're building
A self-serve SaaS where businesses build an AI brand persona and create VISUAL
content (image posts, carousels, short video, captions), saved to their account,
then export or publish it. Visual-first is the differentiator — never reduce this
to a generic text-caption tool.

## Stack
Next.js (App Router) on Vercel · Supabase (Postgres + Auth + RLS + storage) ·
Inngest (background jobs) · a small Railway/Render worker for Flux + FFmpeg ·
Cloudinary (media) · Stripe (billing) · Meta Graph API + TikTok Content Posting API.

## Hard rules
- Multi-tenancy: EVERY table has org_id; EVERY query is scoped to the caller's org.
  Use Supabase RLS — never rely on app code alone for isolation.
- Generation runs in the worker via Inngest jobs, NEVER inside an HTTP request.
- Keep a human approval step before publishing. Do not auto-publish.
- Meter usage against plan limits; hard-stop generation at the cap.
- Secrets only in .env / platform env vars — never in code, never committed.
- Build incrementally; ask before destructive migrations or deletes.

## Conventions
- TypeScript everywhere. Shared types and plan limits live in /lib.
- ESM. Keep the worker callable as a clean service the Inngest jobs invoke.

## Data model
See schema.sql.

## Build order
P0 spine → P1 accounts+billing → P2 onboarding+studio polish →
P3 social publishing → P4 LoRA identity + merch + scale.
Full spec: AI_Persona_SaaS_Build_Roadmap.md.
```

---

## 6. Phase 0 — The Spine

**Goal:** prove the entire creation loop locally for one stubbed user — build a persona → generate a visual + caption → see it saved in the library → edit/regenerate → it persists. No real auth, no billing, no social publishing yet.

**Why first:** de-risk the engine integration and the core studio UX before adding the heavy account/billing/publishing plumbing.

**Claude Code builds:**
- Next.js + Tailwind scaffold with a clean, minimal dashboard shell.
- Postgres (Supabase local or dev) with the §4 schema, seeded with one dev org + user; stub the session (skip real auth for now).
- **Persona Builder** page → writes a `brand_profiles` row.
- **Content Studio** → a "Generate" action that enqueues a job, the worker produces an image (Flux or OpenAI image) + caption (Claude/GPT), uploads to Cloudinary, writes a `content_items` row. Show the result; allow **regenerate** and **edit caption**.
- **Library** page listing saved items by persona with status.
- Wire the generation worker (wrap your existing pipeline) + Inngest dev.

**Done when:** from a clean start, you can create a persona, generate at least one image + caption, see it in the library, edit the caption, regenerate the image, and everything persists after a refresh.

```
We're building the product described in AI_Persona_SaaS_Build_Roadmap.md and CLAUDE.md (read both first).

Build PHASE 0 — THE SPINE only. Single stubbed dev user, no real auth/billing/publishing.

Tasks:
1. Scaffold a Next.js (App Router) + Tailwind + TypeScript app with a clean minimal dashboard shell.
2. Set up Postgres with schema.sql; seed one dev organization + user; stub the session so I'm always "logged in" as that user.
3. Persona Builder page: a guided form (name, niche, voice, visual style preset or free text) that creates a brand_profiles row.
4. Generation worker in /worker: given a brand_profile, generate one image (use OpenAI image gen for now) and a caption (Claude/GPT), upload the image to Cloudinary, and write a content_items row. Run it via an Inngest job, not in the request.
5. Content Studio page: a Generate button that triggers the job for the selected persona, shows the result, and supports Regenerate and Edit Caption.
6. Library page: list saved content_items by persona with status.

Use .env.example for all keys (names only). Build incrementally and ask before any destructive migration. Stop when the Done-when criteria in the roadmap's Phase 0 are met, then summarize what to verify.
```

---

## 7. Phase 1 — Accounts, Multi-Tenancy & Billing

**Goal:** turn the spine into a real SaaS you can charge for — real signup/login, true tenant isolation, plans, usage limits, Stripe.

**Claude Code builds:**
- Supabase Auth (email; OAuth optional); create an `organizations` row + `users` row on signup.
- **RLS on every table**, scoped to the caller's `org_id`; remove the Phase 0 stub.
- **Stripe**: Checkout, subscription, webhooks → set `plan` + limits; a billing/plan page.
- **Usage metering** via `usage_counters`: enforce monthly generation caps + persona-count limits per plan; hard-stop with an upgrade prompt at the cap.
- Account settings page.

**Done when:** a new user signs up, gets fully isolated data (verify RLS by trying to read another org's rows and failing), subscribes in Stripe test mode, generates up to their cap, is blocked + prompted to upgrade at the cap, and canceling downgrades correctly.

```
Read AI_Persona_SaaS_Build_Roadmap.md and CLAUDE.md.

Build PHASE 1 — ACCOUNTS, MULTI-TENANCY & BILLING.

Tasks:
1. Replace the stubbed session with Supabase Auth. On signup, create an organizations row and a users row.
2. Enable RLS on every table with policies scoping rows to the caller's org_id. Verify isolation explicitly.
3. Integrate Stripe: Checkout for signup-to-paid, subscriptions, and webhooks that update plan + limits. Add a billing page.
4. Add usage metering with usage_counters: enforce per-plan monthly generation caps and persona-count limits; hard-stop generation at the cap with an upgrade prompt.
5. Add an account/settings page.

Define plan tiers (free / starter / pro) with sensible generation + persona limits in /lib. Use Stripe test mode. Build incrementally, ask before destructive changes, and verify against Phase 1's Done-when before stopping.
```

---

## 8. Phase 2 — Onboarding Magic & Studio Polish

**Goal:** cut time-to-first-content and deepen the creation tool. Automated URL → draft persona; richer editing; batch creation; a polished, clean UI.

**Claude Code builds:**
- **URL onboarding:** fetch + parse a site → LLM synthesizes a draft `brand_profile` (voice + visual style) the user confirms/edits.
- **Studio upgrades:** generate **variations** and pick from N options; edit prompt/style inline; **carousels**; **short video** (FFmpeg Ken Burns/zoompan on stills); "**add more items**"/batch generate; a `scheduled_for` field + simple calendar view.
- A clean UI/UX pass — this is the "easy interface / clean website" requirement.

**Done when:** a user pastes a URL and gets a usable draft persona in under a minute; can generate variations and choose; produce a short video; batch-generate items; and schedule them.

```
Read AI_Persona_SaaS_Build_Roadmap.md and CLAUDE.md.

Build PHASE 2 — ONBOARDING MAGIC & STUDIO POLISH.

Tasks:
1. URL onboarding: given a URL, fetch and parse the site, then have an LLM draft a brand_profile (voice_json + visual_style_json) the user can edit and confirm.
2. Studio upgrades: generate multiple variations per request and let the user pick; inline prompt/style editing; carousel generation; short video via FFmpeg Ken Burns on generated stills (in the worker); a batch "add more items" action; a scheduled_for field with a simple calendar view.
3. Do a clean visual/UX pass on the whole dashboard so it feels like a polished product.

Keep generation in worker jobs. Build incrementally, ask before destructive changes, verify against Phase 2's Done-when.
```

---

## 9. Phase 3 — Social Publishing (the long pole)

**Goal:** connect customers' Instagram/TikTok and publish approved items.

> Start the Meta + TikTok **app review back at Phase 1** — see §11. Until approval lands, the **export/download to post manually** path stays the default, so launch never blocks on this.

**Claude Code builds:**
- `connected_accounts` + OAuth flows: **Meta Graph API** (Instagram Professional via Facebook Login) and **TikTok Content Posting API**; store + refresh tokens.
- **Publish-on-approval:** push an approved `content_item` to the platform, store `platform_post_id`, mark `published`; scheduled publishing via the queue.
- Keep export/download as the fallback path.

**Done when:** a user connects an IG/TikTok test account, approves an item, and it publishes (immediately or on schedule), with status → `published` and a stored `platform_post_id`.

```
Read AI_Persona_SaaS_Build_Roadmap.md and CLAUDE.md.

Build PHASE 3 — SOCIAL PUBLISHING.

Tasks:
1. connected_accounts + OAuth: Meta Graph API for Instagram Professional accounts, and TikTok Content Posting API. Store access/refresh tokens and handle refresh.
2. Publish-on-approval: when a content_item is approved, publish it to the connected platform, store platform_post_id, and set status=published. Support scheduled publishing via Inngest.
3. Keep the export/download-to-post-manually path as the default fallback for accounts not yet connected.

Note: real publishing requires Meta/TikTok app review (handled separately) — build and test against their sandbox/test accounts. Build incrementally, ask before destructive changes, verify against Phase 3's Done-when.
```

---

## 10. Phase 4 — The Moat & Scale

**Goal:** the differentiation and durability — per-persona visual identity, merch upsell, and infra scaling.

**Claude Code builds:**
- **Per-persona LoRA:** a pipeline to train + store a Flux LoRA per persona (`lora_model_id`) and use it in generation for consistent visual identity (the wedge).
- **Merch upsell:** turn a `content_item` into a Printify product (reuse your SkogsDesign flow); optional storefront link.
- **Scale:** autoscale the worker; add caching; Sentry + a simple cost/usage dashboard. Storage stays on Cloudinary.

**Done when:** a persona can have a trained LoRA used in generation; a user can create a Printify product from an item; load increases are handled without manual intervention; usage/cost is visible.

```
Read AI_Persona_SaaS_Build_Roadmap.md and CLAUDE.md.

Build PHASE 4 — MOAT & SCALE.

Tasks:
1. Per-persona LoRA: pipeline to train and store a Flux LoRA per brand_profile (lora_model_id) and use it during image generation for visual consistency.
2. Merch upsell: turn a content_item into a Printify product (reuse the SkogsDesign Printify flow), with an optional storefront link.
3. Scaling + observability: enable worker autoscaling, add Sentry error tracking, and build a simple usage/cost dashboard. Keep media on Cloudinary.

Build incrementally, ask before destructive changes, verify against Phase 4's Done-when.
```

---

## 11. The one timing rule that can sink the launch

Posting to a customer's Instagram/TikTok requires **platform app review**, which runs for weeks on the platform's clock, not yours:

- **Meta** must approve your app for Instagram publishing permissions; vague use-cases get rejected, so your app description + demo must be tight.
- **TikTok** requires an audit of the Content Posting API before you can post on users' behalf.

**Action:** the moment Phase 1 is shippable and you have a demoable flow, submit both. Build Phases 2–4 while they sit in review. Because you can charge at Phase 1 (export/download model), revenue isn't gated on this.

---

## 12. "Launch ready" =

- A clean website where a user signs up, builds a persona, generates and edits visual content, and it's all saved to their account (P0–P2).
- They can subscribe and are metered against a plan (P1).
- They can either export their content or publish to connected socials (P3).
- Your costs stay bounded by usage limits, and infra scales only when real load demands it (§2).

Everything past that — LoRA identity, merch, deeper automation — is moat and upside (P4), built on a product that's already earning.
