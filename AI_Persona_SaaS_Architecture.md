# AI Visual Persona SaaS — Architecture Spec

**What it is, in one line:** a self-serve tool where a business drops in a URL and gets an ongoing *visual* AI brand persona — image posts, short video, and consistent character identity — that it approves and publishes. Optional merch tie-in via print-on-demand.

**The wedge (don't lose this):** Native and the global pack own "AI text posts on autopilot," and that output is commoditized. Your differentiation is the layer they're weakest at — visual consistency (Flux + per-brand LoRA), video (FFmpeg/Ken Burns), and the ability to turn a post into a product. Every architectural choice below serves "visual-first persona," not "another caption generator."

---

## 1. The core mental model

This is the single most important idea, so internalize it before any code:

> **You already have a single-tenant content engine. A SaaS is that same engine wrapped in a multi-tenant control plane.**

- **The engine** = what you built for Astrid/Haven/Lyra: take a brand definition → generate visuals → optional video → caption. You keep this. You refactor it so the brand definition is a *parameter passed in at runtime*, not a hardcoded `characterBible.js` file.
- **The control plane** = everything around it that makes it safe to hand to strangers: accounts, tenant isolation, onboarding, an approval queue, social publishing, billing, and reliability.

Roughly 80% of the *build* is the control plane, even though the engine is the part that feels like the product. Budgeting your time around that fact is what keeps this project from stalling.

---

## 2. System components (and why each exists)

**Web app (frontend + API).** A marketing/landing page plus an authenticated dashboard: connect accounts, see the approval queue, edit/approve posts, manage billing. Use one full-stack framework so a solo builder isn't juggling two codebases.

**Database.** The source of truth for tenants, brand profiles, content, tokens, and subscriptions. Relational (Postgres) because multi-tenant SaaS is full of one-to-many relationships and you want strict per-tenant isolation.

**The content engine (your existing pipeline, parameterized).** Pulls a brand profile, calls Flux/image gen, optionally FFmpeg for video, GPT/Claude for captions, pushes assets to Cloudinary. Runs as a background worker — never inside a web request.

**Job queue / orchestration.** Generation is slow and multi-step (research → image → video → caption → store). It must run async with retries, so a 40-second Flux+FFmpeg job doesn't time out an HTTP request and a failure doesn't lose the work.

**Integrations layer.** OAuth to each customer's social accounts + publishing on approval. This is the hardest, slowest part (see §5).

**Billing.** Stripe. Plans gate *how much* a tenant can generate, because your AI cost scales directly with usage — billing and cost control are the same problem.

**Storage / CDN.** Cloudinary (you already have it: `dlb3xxeid`). Stores and serves all generated media.

**Observability.** Logs + error tracking (e.g. Sentry). When it breaks for a paying customer you need to know before they tell you.

---

## 3. The data model (the heart of multi-tenancy)

Every table carries an `org_id`. The non-negotiable rule of multi-tenant SaaS: **no query ever runs without scoping to the current tenant.** Postgres Row-Level Security (RLS) enforces this at the database layer so a bug in app code can't leak Tenant A's data to Tenant B.

```
organizations      (id, name, plan, stripe_customer_id, created_at)
users              (id, org_id → organizations, email, role)
brand_profiles     (id, org_id, name, source_url,
                    voice_json, visual_style_json, lora_model_id?, status)
connected_accounts (id, org_id, platform, access_token, refresh_token,
                    expires_at, platform_user_id)
content_items      (id, org_id, brand_profile_id, type[image|video|carousel],
                    caption, asset_url,
                    status[draft|approved|scheduled|published|failed],
                    scheduled_for, published_at, platform_post_id)
generation_jobs    (id, org_id, brand_profile_id, status, cost_tokens,
                    error, created_at)
usage_counters     (org_id, period, items_generated, items_published)
```

Note `brand_profiles` — that's the multi-tenant version of `characterBible.js`. The voice and visual direction become JSON columns; `lora_model_id` is where each customer's trained visual identity lives once you add LoRA per brand.

---

## 4. The generation pipeline, re-architected

1. **Onboarding** — `source_url` → an automated research step (scrape the site, extract what the business does) → an LLM synthesizes a draft `brand_profile` (voice + visual direction). This is the "drop a URL" magic; it's also the part you can fake manually in early versions.
2. **Generation job** (queued) — load brand profile → Flux for stills → optional FFmpeg zoompan/Ken Burns for video → GPT/Claude for caption → upload to Cloudinary → write a `content_item` with status `draft`.
3. **Approval queue** — the customer reviews drafts and approves. **Keep this human checkpoint** — it's both the UX and your platform-compliance buffer (the same "genuine editorial approval" principle you already hold for YouTube). Don't auto-publish.
4. **Publish on approval** — push to the connected account, store `platform_post_id`, mark `published`.

The whole thing is event-driven: a job finishes → it emits an event → the next step picks it up. That's what the orchestration layer (Inngest below) buys you.

---

## 5. The integrations reality (start this early — it's the long pole)

Posting to *someone else's* Instagram or TikTok is not a casual API call. Both platforms gate it behind app review:

- **Instagram** — Instagram Professional/Business accounts via the Meta Graph API + Facebook Login, and Meta must review and approve your app for the publishing permissions. This takes weeks and they reject vague use-cases, so your app description and demo flow have to be tight.
- **TikTok** — the Content Posting API requires an audit before you can publish on users' behalf.

Two consequences:

1. **Begin the Meta/TikTok app-review process the moment you have a demoable flow**, in parallel with everything else. It's the item most likely to block launch, and you can't rush their queue.
2. **Have a "deliver, don't publish" fallback.** In early tiers, generate content and let the customer post it themselves (or schedule via a tool they already use). You earn revenue and dodge the app-review blocker entirely until approval lands. This is also exactly your concierge-MVP path graduating into the product.

---

## 6. Billing & cost control (same problem)

Use **Stripe** (Checkout for signup, Billing for subscriptions, webhooks to update `plan` and limits). Tie plan tiers to **generation volume**, tracked in `usage_counters`, and hard-stop generation when a tenant hits its cap. Why: your marginal cost per customer is real (Flux + LLM + video compute), so an unmetered free-for-all can make a "paying" customer unprofitable. Metering keeps your unit economics positive — the SaaS version of your existing cost-discipline instinct.

---

## 7. Recommended stack (concrete, all JS/TS so it reuses your skills)

```
Web + API:     Next.js (App Router) on Vercel — one repo, React UI + API routes
Database:      Postgres via Supabase — bundles Auth + Postgres + Row-Level Security + storage
Auth:          Supabase Auth — RLS ties every query to the logged-in org for free
Background:    Inngest — durable, multi-step jobs (research → generate → store) with retries,
               no queue infra to run yourself
Heavy compute: a worker on Railway / Render / Fly for Flux calls + FFmpeg
               (NOT Vercel serverless — generation is too long/heavy for serverless limits)
Engine:        your existing Node persona pipeline, extracted into the worker as a callable service
Media/CDN:     Cloudinary (already configured: dlb3xxeid)
Payments:      Stripe (Checkout + Billing + webhooks)
Social:        Meta Graph API (Instagram) + TikTok Content Posting API — both need app review
```

**Why this shape:** Next.js + Supabase + Stripe is the fastest proven path for a solo dev to a real multi-tenant SaaS, and Supabase's RLS solves the scariest part (tenant isolation) at the database layer instead of relying on you never making a query mistake. Splitting the heavy generation onto a dedicated worker is the one non-obvious must — image/video jobs will blow past serverless time limits, so they live somewhere built for long-running compute.

---

## 8. Where n8n fits (an honest nuance)

n8n is excellent for *your own* internal automation — orchestrating Astrid/Haven/Lyra, glue between your tools. But customer-facing, per-tenant generation for a paying product should live in **code you control** (Inngest jobs), not n8n Cloud. Reasons: tenant isolation, error handling, retries, versioning, and not coupling your customers' reliability to a workflow tool's runtime. Keep n8n for SkogsDesign and internal ops; build the product engine natively.

---

## 9. Build sequence (so it's phases, not a 9-month blob)

- **P0 — the spine.** Auth + one org + a *manually entered* brand profile + generate a visual + an approval view. No publishing, no billing. Goal: prove the full multi-tenant loop end-to-end for one tenant.
- **P1 — get paid.** Stripe plans + usage limits. The moment this works, you can charge — even while delivering content manually.
- **P2 — onboarding magic.** Automated URL → brand profile.
- **P3 — publishing.** Wire Meta/TikTok. *(Start their app review back in P0/P1 — it's the long pole.)*
- **P4 — the moat.** Video, per-brand LoRA identity, merch upsell, scale.

Build the spine first; defer the slow integrations but start their *approvals* early. Charging at P1 (before P3) is what keeps revenue flowing during the long build.

---

## 10. What to reuse from SkogsDesign

| You already have | Becomes in the SaaS |
|---|---|
| Persona content pipeline (ArtFlow + persona scripts) | The generation worker (engine) |
| `characterBible.js` | `brand_profiles` schema (voice + visual JSON) |
| Flux + LoRA plan | Per-tenant `lora_model_id` (P4) |
| FFmpeg Ken Burns / video | The video step in the job |
| Cloudinary | Storage/CDN — already done |
| Printify/Etsy flow | Optional merch-upsell module |

SkogsDesign keeps running in parallel as your live proof and R&D — the same engine, just pointed at your own brands. Every improvement you make for customers, your own personas get for free, and vice versa.

---

## 11. Top risks / watch-items

- **Tenant data isolation** — enforce with RLS, not just app logic. The one bug that ends a B2B SaaS is leaking one customer's data to another.
- **AI cost runaway** — meter generation against plan limits; hard-stop at cap.
- **Platform ToS / app review** — slowest external dependency; start early, keep the "deliver, don't publish" fallback.
- **Content liability** — the human approval step is your shield; keep it mandatory.
- **Scope creep** — P0 is *one tenant, one visual, one approval*. Resist building P4 features before the spine works.
