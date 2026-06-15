import { NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

// Simple email sanity check (server-side defence in depth).
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export async function POST(request: Request) {
  let body: { name?: string; email?: string; lang?: string };

  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "invalid_json" }, { status: 400 });
  }

  const name = (body.name ?? "").trim();
  const email = (body.email ?? "").trim().toLowerCase();
  const lang = body.lang === "en" ? "en" : "no";

  if (!email || !EMAIL_RE.test(email)) {
    return NextResponse.json({ error: "invalid_email" }, { status: 400 });
  }
  if (name.length > 120 || email.length > 254) {
    return NextResponse.json({ error: "too_long" }, { status: 400 });
  }

  const supabaseUrl = process.env.SUPABASE_URL;
  const supabaseKey = process.env.SUPABASE_SERVICE_ROLE_KEY;

  // --- Path A: Supabase is configured -> persist to the "waitlist" table ---
  if (supabaseUrl && supabaseKey) {
    try {
      const supabase = createClient(supabaseUrl, supabaseKey, {
        auth: { persistSession: false },
      });

      const { error } = await supabase
        .from("waitlist")
        .insert({ name: name || null, email, lang });

      if (error) {
        // 23505 = unique_violation -> already signed up, treat as success.
        if (error.code === "23505") {
          return NextResponse.json({ ok: true, duplicate: true });
        }
        console.error("[waitlist] Supabase insert failed:", error.message);
        return NextResponse.json({ error: "db_error" }, { status: 500 });
      }

      return NextResponse.json({ ok: true });
    } catch (err) {
      console.error("[waitlist] Unexpected Supabase error:", err);
      return NextResponse.json({ error: "db_error" }, { status: 500 });
    }
  }

  // --- Path B: Supabase not connected yet -> log and succeed ---
  // TODO: Wire up Supabase to persist signups.
  //   1. Create a Supabase project (https://supabase.com).
  //   2. Run the SQL in landing/supabase/schema.sql to create the
  //      "waitlist" table.
  //   3. Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env.local
  //      (and in Vercel project env vars for production).
  // Until then, signups are only logged to the server console below.
  console.log("[waitlist] New signup (Supabase not configured):", {
    name: name || "(no name)",
    email,
    lang,
    at: new Date().toISOString(),
  });

  return NextResponse.json({ ok: true, persisted: false });
}
