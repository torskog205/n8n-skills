"use client";

import { useState } from "react";
import { track } from "@vercel/analytics";
import type { Dictionary, Lang } from "@/lib/i18n";

type Status = "idle" | "submitting" | "success" | "error";

export default function WaitlistForm({
  t,
  lang,
}: {
  t: Dictionary["waitlist"];
  lang: Lang;
}) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [errorMsg, setErrorMsg] = useState("");

  const emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim());

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (status === "submitting") return;

    if (!emailValid) {
      setStatus("error");
      setErrorMsg(t.errorEmail);
      return;
    }

    setStatus("submitting");
    setErrorMsg("");

    // Measure signups vs visits — this page is a demand test.
    track("waitlist_signup", { lang });

    try {
      const res = await fetch("/api/waitlist", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name.trim(), email: email.trim(), lang }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        setStatus("error");
        setErrorMsg(
          data.error === "invalid_email" ? t.errorEmail : t.errorGeneric,
        );
        return;
      }

      setStatus("success");
    } catch {
      setStatus("error");
      setErrorMsg(t.errorGeneric);
    }
  }

  if (status === "success") {
    return (
      <div
        className="rounded-2xl border border-accent/20 bg-accent-soft p-8 text-center"
        role="status"
        aria-live="polite"
      >
        <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-accent text-white">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth={2.5}
            strokeLinecap="round"
            strokeLinejoin="round"
            className="h-6 w-6"
            aria-hidden="true"
          >
            <path d="M20 6 9 17l-5-5" />
          </svg>
        </div>
        <h3 className="text-xl font-bold text-slate-900">{t.successTitle}</h3>
        <p className="mt-2 text-slate-600">{t.successBody}</p>
      </div>
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      noValidate
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8"
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label
            htmlFor="wl-name"
            className="mb-1.5 block text-sm font-medium text-slate-700"
          >
            {t.name}
          </label>
          <input
            id="wl-name"
            name="name"
            type="text"
            autoComplete="name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder={t.namePlaceholder}
            className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 placeholder:text-slate-400 focus:border-accent focus:outline-none focus:ring-4 focus:ring-accent/20"
          />
        </div>
        <div>
          <label
            htmlFor="wl-email"
            className="mb-1.5 block text-sm font-medium text-slate-700"
          >
            {t.email}
          </label>
          <input
            id="wl-email"
            name="email"
            type="email"
            inputMode="email"
            autoComplete="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder={t.emailPlaceholder}
            className="w-full rounded-xl border border-slate-300 px-4 py-3 text-slate-900 placeholder:text-slate-400 focus:border-accent focus:outline-none focus:ring-4 focus:ring-accent/20"
          />
        </div>
      </div>

      {status === "error" && (
        <p className="mt-3 text-sm font-medium text-red-600" role="alert">
          {errorMsg}
        </p>
      )}

      <button
        type="submit"
        disabled={status === "submitting"}
        className="btn-accent mt-5 w-full disabled:cursor-not-allowed disabled:opacity-70"
      >
        {status === "submitting" ? t.submitting : t.submit}
      </button>

      <p className="mt-3 text-center text-xs text-slate-500">{t.privacy}</p>
    </form>
  );
}
