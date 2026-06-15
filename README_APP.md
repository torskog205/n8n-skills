# AI Persona Studio — Phase 0 (The Spine)

A self-serve studio where a business builds an AI brand **persona** and generates
**visual content** (image + caption), saved to its account. This is **Phase 0**
from `AI_Persona_SaaS_Build_Roadmap.md`: the full creation loop proven locally for
a single **stubbed dev user** — no real auth, billing, or social publishing yet.

> Built per the roadmap's "drop this into a repo and run the phases" model. The
> app lives alongside the existing repository content; nothing pre-existing was
> modified or removed.

## What works in Phase 0

- **Dashboard shell** — clean Tailwind sidebar layout (`Dashboard / Personas / Studio / Library`).
- **Persona Builder** (`/personas/new`) — guided form (name, niche, voice/tone, themes,
  visual style preset **or** free-text description, palette) → writes a `brand_profiles` row.
- **Content Studio** (`/studio`) — pick a persona, **Generate** (enqueues an Inngest job),
  watch it render, **Regenerate** the image (keeps an edited caption), and **Edit Caption**.
- **Library** (`/library`) — every `content_items` row, grouped by persona, with a status badge.
- **Generation worker** (`/worker`) — given a brand profile, generates one image
  (OpenAI image gen) + caption (Claude or GPT), uploads to Cloudinary, writes a
  `content_items` row. **Runs in an Inngest job, never inside the HTTP request.**

### Mock mode (zero external accounts)

Every external integration has a local fallback so the whole spine runs on a clean
checkout with no API keys. When a key is missing (or `USE_MOCK_GENERATION=true`):

| Service | Real | Mock fallback |
|---|---|---|
| Image | OpenAI `gpt-image-1` | seeded SVG placeholder (regenerate → visibly different) |
| Caption | Claude / GPT | templated caption from the persona's voice + themes |
| Storage | Cloudinary upload | file written to `/public/generated`, served by the app |

Drop real keys into `.env.local` and the same code path uses the real services.

## Architecture

```
/app                 Next.js (App Router): dashboard pages + /app/api route handlers
/worker              the generation "engine": image.ts · caption.ts · storage.ts · generate.ts
/inngest             Inngest client + the generate-content function (durable, retried)
/lib                 db client · session stub · repo (org-scoped queries) · types · prompts
/scripts             setup-db · seed · smoke-generate (engine test, no Next/Inngest)
schema.sql           full §4 data model (RLS deferred to Phase 1 — see comments)
seed.sql             one dev organization + one dev user (fixed UUIDs)
.env.example         every key, names only
```

Multi-tenancy rule (enforced now in app code, by RLS in Phase 1): **every** query is
scoped to the caller's `org_id` via `getSession()` + the `/lib/repo` layer.

## Run it locally

**Prereqs:** Node 20+, a Postgres database.

```bash
# 1. install
npm install

# 2. configure env (mock mode needs only DATABASE_URL)
cp .env.example .env.local        # used by Next.js
cp .env.example .env              # used by the scripts/worker
#   set DATABASE_URL; leave keys blank to use mock mode (USE_MOCK_GENERATION=true)

# 3. create schema + seed the dev org/user (idempotent, non-destructive)
npm run db:setup

# 4a. run the app
npm run dev                       # http://localhost:3000

# 4b. in a second terminal, run the Inngest dev server (processes generation jobs)
npx inngest-cli@latest dev -u http://localhost:3000/api/inngest
```

Open http://localhost:3000 → build a persona → Studio → **Generate**.

> Generation only completes while the **Inngest dev server is running** — that's where
> the job executes. Use `npm run dev` (not `npm start`); the Inngest SDK only targets the
> local dev server in development mode.

### Handy scripts

```bash
npm run worker:smoke   # exercise the engine end-to-end without Next/Inngest
npm run typecheck      # tsc --noEmit
npm run build          # production build
npm run db:reset       # DROP + recreate schema (DESTRUCTIVE — asks nothing, run intentionally)
```

## Verify the Phase 0 "Done-when"

From a clean start you can: create a persona → generate ≥1 image + caption → see it in
the library → edit the caption → regenerate the image → and everything persists after a
refresh. All six were verified over the real HTTP + Inngest path.

## Not in Phase 0 (by design)

Real auth/RLS, Stripe/usage metering, URL onboarding, variations/carousels/video, and
social publishing are Phases 1–4. The session is stubbed and RLS is left commented in
`schema.sql` with the exact Phase 1 hand-off noted inline.
