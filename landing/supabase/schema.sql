-- Waitlist table for the landing page.
-- Run this in the Supabase SQL editor (or via the CLI) once, then set
-- SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in your environment.

create table if not exists public.waitlist (
  id          uuid primary key default gen_random_uuid(),
  name        text,
  email       text not null unique,
  lang        text not null default 'no',
  created_at  timestamptz not null default now()
);

-- The API route uses the service role key, which bypasses RLS. We still
-- enable RLS and add NO public policies, so the anon/public key cannot
-- read or write this table directly from the browser.
alter table public.waitlist enable row level security;
