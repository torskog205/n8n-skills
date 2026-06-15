"use client";

import { useEffect, useState } from "react";
import { track } from "@vercel/analytics";
import { dictionaries, type Lang } from "@/lib/i18n";
import WaitlistForm from "@/components/WaitlistForm";

const STORAGE_KEY = "lang";

export default function Page() {
  const [lang, setLang] = useState<Lang>("no");
  const t = dictionaries[lang];

  // Restore the visitor's previous choice; default stays Norwegian.
  useEffect(() => {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved === "no" || saved === "en") setLang(saved);
  }, []);

  function changeLang(next: Lang) {
    setLang(next);
    window.localStorage.setItem(STORAGE_KEY, next);
    document.documentElement.lang = next === "no" ? "no" : "en";
  }

  // CTA click counter so visits-vs-signups can be measured (demand test).
  function onCtaClick(location: string) {
    track("cta_click", { location, lang });
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Header
        t={t}
        lang={lang}
        onLangChange={changeLang}
        onCtaClick={() => onCtaClick("header")}
      />

      <main className="flex-1">
        <Hero t={t} onCtaClick={() => onCtaClick("hero")} />
        <Problem t={t} />
        <HowItWorks t={t} />
        <Features t={t} />
        <Pricing t={t} onCtaClick={() => onCtaClick("pricing")} />
        <Waitlist t={t} lang={lang} />
      </main>

      <Footer t={t} />
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Header + language toggle                                                   */
/* -------------------------------------------------------------------------- */

function Header({
  t,
  lang,
  onLangChange,
  onCtaClick,
}: {
  t: (typeof dictionaries)["no"];
  lang: Lang;
  onLangChange: (l: Lang) => void;
  onCtaClick: () => void;
}) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-100 bg-white/80 backdrop-blur-md">
      <div className="container-page flex h-16 items-center justify-between">
        <a href="#top" className="flex items-center gap-2">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent text-sm font-bold text-white">
            P
          </span>
          <span className="text-lg font-bold tracking-tight">Postly</span>
        </a>

        <div className="flex items-center gap-3">
          <LangToggle lang={lang} onChange={onLangChange} />
          <a
            href="#waitlist"
            onClick={onCtaClick}
            className="hidden rounded-full bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-slate-700 sm:inline-flex"
          >
            {t.nav.cta}
          </a>
        </div>
      </div>
    </header>
  );
}

function LangToggle({
  lang,
  onChange,
}: {
  lang: Lang;
  onChange: (l: Lang) => void;
}) {
  return (
    <div
      className="inline-flex items-center rounded-full border border-slate-200 bg-slate-50 p-0.5 text-sm font-medium"
      role="group"
      aria-label="Language"
    >
      {(["no", "en"] as Lang[]).map((l) => (
        <button
          key={l}
          type="button"
          onClick={() => onChange(l)}
          aria-pressed={lang === l}
          className={`rounded-full px-3 py-1 transition-colors ${
            lang === l
              ? "bg-white text-slate-900 shadow-sm"
              : "text-slate-500 hover:text-slate-800"
          }`}
        >
          {l === "no" ? "NO" : "EN"}
        </button>
      ))}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Hero                                                                       */
/* -------------------------------------------------------------------------- */

function Hero({
  t,
  onCtaClick,
}: {
  t: (typeof dictionaries)["no"];
  onCtaClick: () => void;
}) {
  return (
    <section
      id="top"
      className="relative overflow-hidden bg-gradient-to-b from-accent-soft/60 to-white"
    >
      {/* subtle accent glow */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -top-24 left-1/2 h-72 w-[36rem] -translate-x-1/2 rounded-full bg-accent/20 blur-3xl"
      />
      <div className="container-page relative py-20 text-center sm:py-28">
        <span className="inline-flex animate-fade-up items-center gap-2 rounded-full border border-accent/20 bg-white px-4 py-1.5 text-sm font-medium text-accent shadow-sm">
          <span className="h-2 w-2 rounded-full bg-accent" />
          {t.hero.badge}
        </span>

        <h1 className="mx-auto mt-6 max-w-3xl animate-fade-up text-4xl font-extrabold leading-tight tracking-tight text-slate-900 sm:text-6xl">
          {t.hero.title}{" "}
          <span className="bg-gradient-to-r from-accent to-violet-500 bg-clip-text text-transparent">
            {t.hero.titleAccent}
          </span>
        </h1>

        <p className="mx-auto mt-6 max-w-2xl animate-fade-up text-lg leading-relaxed text-slate-600 sm:text-xl">
          {t.hero.subtitle}
        </p>

        <div className="mt-8 flex animate-fade-up flex-col items-center gap-3">
          <a href="#waitlist" onClick={onCtaClick} className="btn-accent text-lg">
            {t.hero.cta}
            <span aria-hidden="true">→</span>
          </a>
          <p className="text-sm text-slate-500">{t.hero.ctaNote}</p>
        </div>

        <p className="mt-12 text-sm font-medium uppercase tracking-wider text-slate-400">
          {t.hero.socialProof}
        </p>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Problem                                                                    */
/* -------------------------------------------------------------------------- */

function Problem({ t }: { t: (typeof dictionaries)["no"] }) {
  return (
    <section className="container-page py-20 sm:py-24">
      <div className="mx-auto max-w-2xl text-center">
        <p className="kicker">{t.problem.kicker}</p>
        <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
          {t.problem.title}
        </h2>
      </div>

      <div className="mt-12 grid gap-6 md:grid-cols-3">
        {t.problem.items.map((item) => (
          <div
            key={item.title}
            className="rounded-2xl border border-slate-200 bg-slate-50/60 p-6"
          >
            <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-white text-xl shadow-sm">
              ✕
            </div>
            <h3 className="text-lg font-semibold text-slate-900">
              {item.title}
            </h3>
            <p className="mt-2 text-slate-600">{item.body}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  How it works                                                               */
/* -------------------------------------------------------------------------- */

function HowItWorks({ t }: { t: (typeof dictionaries)["no"] }) {
  return (
    <section id="how" className="bg-slate-50 py-20 sm:py-24">
      <div className="container-page">
        <div className="mx-auto max-w-2xl text-center">
          <p className="kicker">{t.how.kicker}</p>
          <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            {t.how.title}
          </h2>
          <p className="mt-3 text-lg text-slate-600">{t.how.subtitle}</p>
        </div>

        <div className="mt-14 grid gap-8 md:grid-cols-3">
          {t.how.steps.map((step, i) => (
            <div key={step.title} className="relative text-center">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-accent text-xl font-bold text-white shadow-md">
                {i + 1}
              </div>
              <h3 className="mt-5 text-xl font-semibold text-slate-900">
                {step.title}
              </h3>
              <p className="mt-2 text-slate-600">{step.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Features                                                                   */
/* -------------------------------------------------------------------------- */

const FEATURE_ICONS = ["🎯", "💡", "🌍", "📷"];

function Features({ t }: { t: (typeof dictionaries)["no"] }) {
  return (
    <section id="features" className="container-page py-20 sm:py-24">
      <div className="mx-auto max-w-2xl text-center">
        <p className="kicker">{t.features.kicker}</p>
        <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
          {t.features.title}
        </h2>
      </div>

      <div className="mt-12 grid gap-6 sm:grid-cols-2">
        {t.features.items.map((item, i) => (
          <div
            key={item.title}
            className="flex gap-4 rounded-2xl border border-slate-200 p-6 transition-shadow hover:shadow-md"
          >
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-accent-soft text-2xl">
              {FEATURE_ICONS[i]}
            </div>
            <div>
              <h3 className="text-lg font-semibold text-slate-900">
                {item.title}
              </h3>
              <p className="mt-1.5 text-slate-600">{item.body}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Pricing teaser                                                             */
/* -------------------------------------------------------------------------- */

function Pricing({
  t,
  onCtaClick,
}: {
  t: (typeof dictionaries)["no"];
  onCtaClick: () => void;
}) {
  return (
    <section id="pricing" className="bg-slate-50 py-20 sm:py-24">
      <div className="container-page">
        <div className="mx-auto max-w-lg overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
          <div className="bg-gradient-to-br from-accent to-violet-500 p-8 text-center text-white">
            <p className="text-sm font-semibold uppercase tracking-wider text-white/80">
              {t.pricing.kicker}
            </p>
            <h2 className="mt-2 text-2xl font-bold">{t.pricing.title}</h2>
            <div className="mt-5 flex items-end justify-center gap-1">
              <span className="text-5xl font-extrabold">{t.pricing.price}</span>
              <span className="mb-1.5 text-lg text-white/80">
                {t.pricing.period}
              </span>
            </div>
          </div>

          <div className="p-8">
            <ul className="space-y-3">
              {t.pricing.bullets.map((b) => (
                <li key={b} className="flex items-start gap-3 text-slate-700">
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth={2.5}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    className="mt-0.5 h-5 w-5 shrink-0 text-accent"
                    aria-hidden="true"
                  >
                    <path d="M20 6 9 17l-5-5" />
                  </svg>
                  <span>{b}</span>
                </li>
              ))}
            </ul>

            <a
              href="#waitlist"
              onClick={onCtaClick}
              className="btn-accent mt-7 w-full"
            >
              {t.pricing.cta}
            </a>
            <p className="mt-4 text-center text-xs text-slate-500">
              {t.pricing.note}
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Waitlist                                                                   */
/* -------------------------------------------------------------------------- */

function Waitlist({
  t,
  lang,
}: {
  t: (typeof dictionaries)["no"];
  lang: Lang;
}) {
  return (
    <section id="waitlist" className="container-page py-20 sm:py-28">
      <div className="mx-auto max-w-xl">
        <div className="mb-8 text-center">
          <p className="kicker">{t.waitlist.kicker}</p>
          <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            {t.waitlist.title}
          </h2>
          <p className="mt-3 text-lg text-slate-600">{t.waitlist.subtitle}</p>
        </div>
        <WaitlistForm t={t.waitlist} lang={lang} />
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Footer                                                                     */
/* -------------------------------------------------------------------------- */

function Footer({ t }: { t: (typeof dictionaries)["no"] }) {
  const year = new Date().getFullYear();
  return (
    <footer className="border-t border-slate-100 bg-white">
      <div className="container-page flex flex-col items-center justify-between gap-6 py-10 sm:flex-row">
        <div className="flex items-center gap-2">
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-accent text-xs font-bold text-white">
            P
          </span>
          <span className="font-bold tracking-tight">Postly</span>
        </div>
        <p className="max-w-md text-center text-sm text-slate-500 sm:text-left">
          {t.footer.tagline}
        </p>
        <p className="text-sm text-slate-400">
          © {year} Postly · {t.footer.madeWith}
        </p>
      </div>
    </footer>
  );
}
