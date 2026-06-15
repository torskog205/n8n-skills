# Postly — AI marketing content landing page

A single-page, mobile-first landing page for an AI marketing-content tool for
small businesses. Built with **Next.js (App Router)** + **Tailwind CSS** and
deploy-ready for **Vercel**.

This page is a **demand test**: it measures visits vs. signups via Vercel
Analytics so you can validate interest before building the full product.

## What's on the page

1. **Hero** — headline + one-line subheadline + a single primary CTA
   ("Få tidlig tilgang"), next to a **phone mockup** showing an example
   finished post (image + caption).
2. **Problem** — du vet ikke hva du skal poste / du har ikke tid / byrå er dyrt.
3. **How it works** — 3 steps: describe your business → get ready-made
   suggestions → copy & post.
4. **"Funker for din bedrift"** — example post cards for a café, a salon and a
   gym, so visitors instantly see it fits them.
5. **Pricing teaser** — "Fra 99 kr/måned" + CTA.
6. **Trust row** — "Laget i Norge" 🇳🇴, a founder photo placeholder + honest
   line, and a "X bedrifter på ventelisten" counter.
7. **Waitlist form** — name + email, saved to Supabase (with a console.log fallback).
8. **Footer.**

Extras:

- 🇳🇴 / 🇬🇧 **Language toggle** top-right (default Norwegian), remembered in `localStorage`.
- 📊 **Vercel Analytics** + custom events: `cta_click` (per location) and `waitlist_signup`.
- 🎨 Scandinavian-clean aesthetic: warm paper background, generous whitespace,
  rounded corners, soft shadows, and one warm accent colour (terracotta `#C2694C`).

### Placeholders to swap before launch

- **Product name** "Postly" (header / footer / metadata).
- **Founder** name, role and photo ("Mari Haugen" + initials avatar) in the trust row.
- **Waitlist counter** `WAITLIST_COUNT` in `app/page.tsx`.
- The post **images** are tasteful CSS placeholders standing in for the user's
  own uploaded photos — no external image dependency.

## Tech

- Next.js 14 (App Router) + React 18
- Tailwind CSS 3
- `@vercel/analytics`
- `@supabase/supabase-js` (optional — see below)

---

## Run locally on Windows

You need **Node.js 18.18+** (20 LTS recommended). Get it from
<https://nodejs.org> and install with the defaults.

Open **PowerShell** (or Windows Terminal / Command Prompt) and run:

```powershell
# 1. Go into the landing app folder
cd landing

# 2. Install dependencies
npm install

# 3. (Optional) create your env file for Supabase
copy .env.local.example .env.local
#    Leave it blank for now — the waitlist will log signups to the
#    terminal instead of saving to a database.

# 4. Start the dev server
npm run dev
```

Then open <http://localhost:3000> in your browser. Edits hot-reload.

When you submit the waitlist form without Supabase configured, you'll see the
signup printed in the PowerShell window where `npm run dev` is running, e.g.:

```
[waitlist] New signup (Supabase not configured): { name: 'Kari', email: 'kari@bedriften.no', ... }
```

To test the production build locally:

```powershell
npm run build
npm run start
```

---

## Connect Supabase (optional, to actually store signups)

The waitlist works without Supabase (it logs to the console). To persist
signups to a database:

1. Create a free project at <https://supabase.com>.
2. In the Supabase dashboard open **SQL Editor**, paste the contents of
   [`supabase/schema.sql`](./supabase/schema.sql), and run it. This creates the
   `waitlist` table.
3. In **Project Settings → API**, copy:
   - the **Project URL** → `SUPABASE_URL`
   - the **service_role** secret key → `SUPABASE_SERVICE_ROLE_KEY`
4. Put them in `.env.local`:

   ```
   SUPABASE_URL=https://YOUR-PROJECT.supabase.co
   SUPABASE_SERVICE_ROLE_KEY=YOUR-SERVICE-ROLE-KEY
   ```

5. Restart `npm run dev`. New signups now land in your `waitlist` table.

> ⚠️ The **service_role** key is secret and only ever used in the server-side
> API route (`app/api/waitlist/route.ts`). Never commit it or expose it to the
> browser. `.env.local` is git-ignored.

---

## Deploy to Vercel

1. Push this repo to GitHub (already done if you're reading this on GitHub).
2. Go to <https://vercel.com/new> and **import** the repository.
3. **Important — set the Root Directory** to `landing` (since the app lives in a
   subfolder). Vercel will auto-detect Next.js; leave the build settings as the
   defaults.
4. (Optional) Under **Environment Variables**, add `SUPABASE_URL` and
   `SUPABASE_SERVICE_ROLE_KEY` if you set up Supabase above.
5. Click **Deploy**. You'll get a live URL in ~1 minute.

### Measuring the demand test

Vercel Analytics is already wired up (`<Analytics />` in `app/layout.tsx`).

1. In the Vercel project, open the **Analytics** tab and enable Web Analytics
   (one click; free tier is fine).
2. Visits are tracked automatically. Signups and CTA clicks are tracked as
   custom events:
   - `cta_click` — fired on every CTA button (with a `location` property:
     `header` / `hero` / `pricing`).
   - `waitlist_signup` — fired when the form is submitted.
3. Compare visits vs. `waitlist_signup` events to get your conversion rate.

---

## Project structure

```
landing/
├── app/
│   ├── api/waitlist/route.ts   # POST endpoint: Supabase insert or console.log fallback
│   ├── globals.css             # Tailwind + small component classes
│   ├── layout.tsx              # Fonts, metadata, Vercel Analytics
│   └── page.tsx                # The single page (all sections + language toggle)
├── components/
│   └── WaitlistForm.tsx        # Name + email form with success/error states
├── lib/
│   └── i18n.ts                 # Norwegian + English copy
├── supabase/
│   └── schema.sql              # waitlist table definition
├── .env.local.example
├── tailwind.config.ts
└── package.json
```
