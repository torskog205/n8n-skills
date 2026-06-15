"use client";

import { useEffect, useState } from "react";
import { track } from "@vercel/analytics";
import { dictionaries, type Lang } from "@/lib/i18n";
import PostCard, { type Category } from "@/components/PostCard";
import WaitlistForm from "@/components/WaitlistForm";

const STORAGE_KEY = "lang";

// Waitlist counter shown in the trust row. Update as signups grow, or wire it
// to a live count from Supabase later.
const WAITLIST_COUNT = 137;

const CASE_CATEGORIES: Category[] = ["cafe", "salon", "gym"];

type Dict = (typeof dictionaries)["no"];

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
    document.documentElement.lang = next;
  }

  // CTA click counter so visits-vs-signups can be measured (demand test).
  function onCtaClick(location: string) {
    track("cta_click", { location, lang });
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Header t={t} lang={lang} onLangChange={changeLang} />

      <main className="flex-1">
        <Hero t={t} lang={lang} onCtaClick={() => onCtaClick("hero")} />
        <Problem t={t} />
        <HowItWorks t={t} />
        <Cases t={t} />
        <Pricing t={t} onCtaClick={() => onCtaClick("pricing")} />
        <Trust t={t} />
        <Waitlist t={t} lang={lang} />
      </main>

      <Footer t={t} />
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Header + language toggle (top-right)                                       */
/* -------------------------------------------------------------------------- */

function Header({
  t,
  lang,
  onLangChange,
}: {
  t: Dict;
  lang: Lang;
  onLangChange: (l: Lang) => void;
}) {
  return (
    <header className="sticky top-0 z-30 border-b border-stone-100 bg-paper/85 backdrop-blur-md">
      <div className="container-page flex h-16 items-center justify-between">
        <a href="#top" className="flex items-center gap-2">
          <Logo />
          <span className="text-lg font-bold tracking-tight text-stone-900">
            Postly
          </span>
        </a>

        <div className="flex items-center gap-3">
          <LangToggle lang={lang} onChange={onLangChange} />
          <a
            href="#waitlist"
            className="hidden rounded-full bg-accent px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-accent-hover sm:inline-flex"
          >
            {t.nav.cta}
          </a>
        </div>
      </div>
    </header>
  );
}

function Logo() {
  return (
    <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-accent text-sm font-bold text-white">
      P
    </span>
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
      className="inline-flex items-center rounded-full border border-stone-200 bg-white p-0.5 text-sm font-medium"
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
              ? "bg-accent-soft text-accent"
              : "text-stone-500 hover:text-stone-800"
          }`}
        >
          {l === "no" ? "NO" : "EN"}
        </button>
      ))}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Hero — text + phone mockup                                                 */
/* -------------------------------------------------------------------------- */

function Hero({
  t,
  lang,
  onCtaClick,
}: {
  t: Dict;
  lang: Lang;
  onCtaClick: () => void;
}) {
  return (
    <section id="top" className="container-page py-16 sm:py-24">
      <div className="grid items-center gap-12 lg:grid-cols-2 lg:gap-8">
        {/* copy */}
        <div className="animate-fade-up text-center lg:text-left">
          <span className="inline-flex items-center gap-2 rounded-full border border-accent/15 bg-accent-soft px-4 py-1.5 text-sm font-medium text-accent">
            <span className="h-1.5 w-1.5 rounded-full bg-accent" />
            {t.hero.pill}
          </span>

          <h1 className="mt-6 text-4xl font-extrabold leading-[1.1] tracking-tight text-stone-900 sm:text-5xl">
            {t.hero.title}
          </h1>

          <p className="mx-auto mt-5 max-w-md text-lg leading-relaxed text-stone-600 lg:mx-0">
            {t.hero.subtitle}
          </p>

          <div className="mt-8 flex flex-col items-center gap-3 lg:items-start">
            <a href="#waitlist" onClick={onCtaClick} className="btn-accent text-lg">
              {t.hero.cta}
              <span aria-hidden="true">→</span>
            </a>
            <p className="text-sm text-stone-500">{t.hero.ctaNote}</p>
          </div>
        </div>

        {/* phone mockup */}
        <div className="flex justify-center lg:justify-end">
          <PhoneMockup post={t.hero.post} lang={lang} />
        </div>
      </div>
    </section>
  );
}

function PhoneMockup({
  post,
  lang,
}: {
  post: Dict["hero"]["post"];
  lang: Lang;
}) {
  return (
    <div className="relative animate-fade-up">
      {/* soft warm halo behind the phone */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 -z-10 translate-y-6 scale-95 rounded-[3rem] bg-accent-soft blur-2xl"
      />
      <div className="w-[258px] rounded-[2.6rem] border-[11px] border-stone-900 bg-stone-900 shadow-soft sm:w-[280px]">
        <div className="overflow-hidden rounded-[1.8rem] bg-white">
          {/* notch */}
          <div className="flex h-8 items-center justify-center bg-white">
            <div className="h-4 w-20 rounded-full bg-stone-900/90" />
          </div>
          <PostCard post={post} category="cafe" />
        </div>
      </div>

      {/* floating "your photo" chip — reinforces feature #2 */}
      <div className="absolute -left-3 bottom-16 flex items-center gap-1.5 rounded-full bg-white px-3 py-1.5 text-xs font-semibold text-stone-700 shadow-card sm:-left-6">
        <span aria-hidden="true">📷</span>
        {lang === "no" ? "Ditt bilde + AI" : "Your photo + AI"}
      </div>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Problem                                                                    */
/* -------------------------------------------------------------------------- */

function Problem({ t }: { t: Dict }) {
  return (
    <section className="bg-white py-16 sm:py-20">
      <div className="container-page">
        <h2 className="text-center text-3xl font-bold tracking-tight text-stone-900 sm:text-4xl">
          {t.problem.title}
        </h2>

        <div className="mx-auto mt-10 grid max-w-4xl gap-5 sm:grid-cols-3">
          {t.problem.items.map((item) => (
            <div key={item.title} className="card p-6 text-center sm:text-left">
              <h3 className="text-lg font-semibold text-stone-900">
                {item.title}
              </h3>
              <p className="mt-2 leading-relaxed text-stone-600">{item.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  How it works                                                               */
/* -------------------------------------------------------------------------- */

function HowItWorks({ t }: { t: Dict }) {
  return (
    <section id="how" className="py-16 sm:py-24">
      <div className="container-page">
        <div className="mx-auto max-w-2xl text-center">
          <p className="kicker">{t.how.kicker}</p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-stone-900 sm:text-4xl">
            {t.how.title}
          </h2>
        </div>

        <div className="mt-12 grid gap-8 sm:grid-cols-3">
          {t.how.steps.map((step, i) => (
            <div key={step.title} className="text-center">
              <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-accent-soft text-lg font-bold text-accent">
                {i + 1}
              </div>
              <h3 className="mt-5 text-xl font-semibold text-stone-900">
                {step.title}
              </h3>
              <p className="mx-auto mt-2 max-w-xs leading-relaxed text-stone-600">
                {step.body}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Cases — "Funker for din bedrift"                                           */
/* -------------------------------------------------------------------------- */

function Cases({ t }: { t: Dict }) {
  return (
    <section id="examples" className="bg-white py-16 sm:py-24">
      <div className="container-page">
        <div className="mx-auto max-w-2xl text-center">
          <p className="kicker">{t.cases.kicker}</p>
          <h2 className="mt-2 text-3xl font-bold tracking-tight text-stone-900 sm:text-4xl">
            {t.cases.title}
          </h2>
          <p className="mt-3 text-lg text-stone-600">{t.cases.subtitle}</p>
        </div>

        <div className="mx-auto mt-12 grid max-w-4xl gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {t.cases.items.map((post, i) => (
            <PostCard
              key={post.business}
              post={post}
              category={CASE_CATEGORIES[i]}
              className="card"
            />
          ))}
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Pricing teaser                                                             */
/* -------------------------------------------------------------------------- */

function Pricing({ t, onCtaClick }: { t: Dict; onCtaClick: () => void }) {
  return (
    <section id="pricing" className="py-16 sm:py-24">
      <div className="container-page">
        <div className="mx-auto max-w-md">
          <div className="card overflow-hidden p-8 text-center">
            <p className="kicker">{t.pricing.kicker}</p>
            <h2 className="mt-2 text-2xl font-bold text-stone-900">
              {t.pricing.title}
            </h2>

            <div className="mt-5 flex items-end justify-center gap-1">
              <span className="text-5xl font-extrabold text-accent">
                {t.pricing.price}
              </span>
              <span className="mb-1.5 text-lg text-stone-500">
                {t.pricing.period}
              </span>
            </div>

            <ul className="mx-auto mt-7 max-w-xs space-y-3 text-left">
              {t.pricing.bullets.map((b) => (
                <li key={b} className="flex items-start gap-3 text-stone-700">
                  <CheckIcon />
                  <span>{b}</span>
                </li>
              ))}
            </ul>

            <a
              href="#waitlist"
              onClick={onCtaClick}
              className="btn-accent mt-8 w-full"
            >
              {t.pricing.cta}
            </a>
            <p className="mt-4 text-xs text-stone-500">{t.pricing.note}</p>
          </div>
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Trust row                                                                  */
/* -------------------------------------------------------------------------- */

function Trust({ t }: { t: Dict }) {
  const counterLabel = t.trust.waitlistLabel.replace(
    "{count}",
    String(WAITLIST_COUNT),
  );

  return (
    <section className="py-8 sm:py-12">
      <div className="container-page">
        <div className="mx-auto max-w-3xl rounded-3xl bg-accent-soft/70 p-8 sm:p-12">
          {/* pills */}
          <div className="flex flex-wrap items-center justify-center gap-3">
            <span className="inline-flex items-center gap-2 rounded-full bg-white px-4 py-2 text-sm font-medium text-stone-700 shadow-card">
              <NorwayFlag />
              {t.trust.madeInNorway}
            </span>
            <span className="inline-flex items-center gap-2 rounded-full bg-white px-4 py-2 text-sm font-medium text-stone-700 shadow-card">
              <span className="h-2 w-2 rounded-full bg-accent" />
              {counterLabel}
            </span>
          </div>

          {/* founder */}
          <figure className="mt-8 flex flex-col items-center text-center">
            <FounderAvatar name={t.trust.founderName} />
            <blockquote className="mt-4 max-w-xl text-lg leading-relaxed text-stone-700">
              “{t.trust.founderQuote}”
            </blockquote>
            <figcaption className="mt-4 text-sm text-stone-500">
              <span className="font-semibold text-stone-800">
                {t.trust.founderName}
              </span>{" "}
              · {t.trust.founderRole}
            </figcaption>
          </figure>
        </div>
      </div>
    </section>
  );
}

function FounderAvatar({ name }: { name: string }) {
  const initials = name
    .split(" ")
    .map((w) => w[0])
    .slice(0, 2)
    .join("");
  return (
    <div className="flex h-16 w-16 items-center justify-center rounded-full bg-white text-lg font-bold text-accent shadow-card ring-2 ring-white">
      {/* Founder photo placeholder — swap for a real headshot. */}
      {initials}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/*  Waitlist                                                                   */
/* -------------------------------------------------------------------------- */

function Waitlist({ t, lang }: { t: Dict; lang: Lang }) {
  return (
    <section id="waitlist" className="bg-white py-16 sm:py-24">
      <div className="container-page">
        <div className="mx-auto max-w-xl">
          <div className="mb-8 text-center">
            <p className="kicker">{t.waitlist.kicker}</p>
            <h2 className="mt-2 text-3xl font-bold tracking-tight text-stone-900 sm:text-4xl">
              {t.waitlist.title}
            </h2>
            <p className="mt-3 text-lg text-stone-600">{t.waitlist.subtitle}</p>
          </div>
          <WaitlistForm t={t.waitlist} lang={lang} />
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/*  Footer                                                                     */
/* -------------------------------------------------------------------------- */

function Footer({ t }: { t: Dict }) {
  const year = new Date().getFullYear();
  return (
    <footer className="border-t border-stone-100 bg-paper">
      <div className="container-page flex flex-col items-center justify-between gap-6 py-10 sm:flex-row">
        <div className="flex items-center gap-2">
          <Logo />
          <span className="font-bold tracking-tight text-stone-900">Postly</span>
        </div>
        <p className="max-w-md text-center text-sm text-stone-500 sm:text-left">
          {t.footer.tagline}
        </p>
        <p className="flex items-center gap-2 text-sm text-stone-400">
          <NorwayFlag />© {year} Postly · {t.footer.madeWith}
        </p>
      </div>
    </footer>
  );
}

/* -------------------------------------------------------------------------- */
/*  Small icons                                                                */
/* -------------------------------------------------------------------------- */

function CheckIcon() {
  return (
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
  );
}

function NorwayFlag() {
  return (
    <svg
      viewBox="0 0 22 16"
      className="h-3.5 w-[19px] shrink-0 rounded-[2px]"
      aria-hidden="true"
    >
      <rect width="22" height="16" fill="#BA0C2F" />
      <rect x="6" width="4" height="16" fill="#fff" />
      <rect y="6" width="22" height="4" fill="#fff" />
      <rect x="7" width="2" height="16" fill="#00205B" />
      <rect y="7" width="22" height="2" fill="#00205B" />
    </svg>
  );
}
