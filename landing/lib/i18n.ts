export type Lang = "no" | "en";

export type Dictionary = {
  nav: { signin: string; cta: string };
  hero: {
    badge: string;
    title: string;
    titleAccent: string;
    subtitle: string;
    cta: string;
    ctaNote: string;
    socialProof: string;
  };
  problem: {
    kicker: string;
    title: string;
    items: { title: string; body: string }[];
  };
  how: {
    kicker: string;
    title: string;
    subtitle: string;
    steps: { title: string; body: string }[];
  };
  features: {
    kicker: string;
    title: string;
    items: { title: string; body: string }[];
  };
  pricing: {
    kicker: string;
    title: string;
    price: string;
    period: string;
    note: string;
    bullets: string[];
    cta: string;
  };
  waitlist: {
    kicker: string;
    title: string;
    subtitle: string;
    name: string;
    namePlaceholder: string;
    email: string;
    emailPlaceholder: string;
    submit: string;
    submitting: string;
    successTitle: string;
    successBody: string;
    errorGeneric: string;
    errorEmail: string;
    privacy: string;
  };
  footer: {
    tagline: string;
    rights: string;
    madeWith: string;
  };
};

export const dictionaries: Record<Lang, Dictionary> = {
  no: {
    nav: { signin: "Logg inn", cta: "Få tidlig tilgang" },
    hero: {
      badge: "Nå i tidlig tilgang",
      title: "Ferdig innhold til sosiale medier",
      titleAccent: "på sekunder",
      subtitle:
        "Beskriv bedriften din én gang, så lager vi ferdige innlegg — bilder og tekst — tilpasset merkevaren din. På norsk eller engelsk. Bygget for deg som driver bedrift, ikke for tekniske eksperter.",
      cta: "Få tidlig tilgang",
      ctaNote: "Gratis å bli med på ventelisten. Ingen kort kreves.",
      socialProof: "Laget for små bedrifter, butikker og enkeltpersonforetak",
    },
    problem: {
      kicker: "Problemet",
      title: "Å poste jevnlig er slitsomt",
      items: [
        {
          title: "Du vet aldri hva du skal poste",
          body: "Det blanke arket stopper deg hver gang. Idéer tar tid du ikke har.",
        },
        {
          title: "Det blir aldri gjort jevnlig",
          body: "Travle uker betyr ingen innlegg, og da glemmer kundene deg.",
        },
        {
          title: "Et byrå er dyrt",
          body: "Tusenvis i måneden for hjelp er ikke et alternativ for en liten bedrift.",
        },
      ],
    },
    how: {
      kicker: "Slik fungerer det",
      title: "Fra idé til innlegg i tre steg",
      subtitle: "Ingen tekniske kunnskaper nødvendig.",
      steps: [
        {
          title: "Beskriv bedriften din",
          body: "Fortell oss hva du driver med, tonen din og hvem du snakker til. Bare én gang.",
        },
        {
          title: "Velg hva du vil lage",
          body: "Kampanje, tilbud, tips eller bak-kulissene — velg, så foreslår vi resten.",
        },
        {
          title: "Kopier og post",
          body: "Få ferdig tekst og bilde tilpasset merkevaren. Lim inn og publiser.",
        },
      ],
    },
    features: {
      kicker: "Funksjoner",
      title: "Bygget rundt din bedrift",
      items: [
        {
          title: "Merkevareprofil som husker deg",
          body: "Vi lærer tonen, fargene og budskapet ditt, så alt innhold føles som deg.",
        },
        {
          title: "Idéer så du aldri møter et blankt ark",
          body: "Få ferske forslag til hva du kan poste — tilpasset bransjen og sesongen.",
        },
        {
          title: "Norsk og engelsk",
          body: "Lag innhold på begge språk med ett klikk. Perfekt for lokale og internasjonale kunder.",
        },
        {
          title: "Bruk dine egne bilder",
          body: "Last opp produktbilder, så setter vi sammen innlegg som ser proffe ut.",
        },
      ],
    },
    pricing: {
      kicker: "Pris",
      title: "Enkelt og forutsigbart",
      price: "Fra 99 kr",
      period: "/måned",
      note: "Endelige priser settes ved lansering. Bli med tidlig for lansertilbud.",
      bullets: [
        "Ubegrenset innholdsidéer",
        "Innlegg på norsk og engelsk",
        "Dine egne bilder og merkevare",
        "Si opp når du vil",
      ],
      cta: "Få tidlig tilgang",
    },
    waitlist: {
      kicker: "Venteliste",
      title: "Bli med på tidlig tilgang",
      subtitle:
        "Vi slipper inn nye brukere gradvis. Skriv deg på, så er du blant de første.",
      name: "Navn",
      namePlaceholder: "Kari Nordmann",
      email: "E-post",
      emailPlaceholder: "kari@bedriften.no",
      submit: "Få tidlig tilgang",
      submitting: "Sender …",
      successTitle: "Du er på listen! 🎉",
      successBody:
        "Takk! Vi sender deg en e-post så snart du kan komme i gang.",
      errorGeneric: "Noe gikk galt. Prøv igjen om et øyeblikk.",
      errorEmail: "Skriv inn en gyldig e-postadresse.",
      privacy: "Vi sender kun relevant info om lansering. Ingen spam.",
    },
    footer: {
      tagline: "Ferdig innhold til sosiale medier — bygget for små bedrifter.",
      rights: "Alle rettigheter forbeholdt.",
      madeWith: "Laget i Norge",
    },
  },
  en: {
    nav: { signin: "Sign in", cta: "Get early access" },
    hero: {
      badge: "Now in early access",
      title: "Ready-to-post social content",
      titleAccent: "in seconds",
      subtitle:
        "Describe your business once, and we generate finished posts — images and captions — tailored to your brand. In Norwegian or English. Built for business owners, not tech experts.",
      cta: "Get early access",
      ctaNote: "Free to join the waitlist. No card required.",
      socialProof: "Made for small businesses, shops and solo founders",
    },
    problem: {
      kicker: "The problem",
      title: "Posting consistently is exhausting",
      items: [
        {
          title: "You never know what to post",
          body: "The blank page stops you every time. Ideas take time you don't have.",
        },
        {
          title: "It never happens regularly",
          body: "Busy weeks mean no posts — and then customers forget you exist.",
        },
        {
          title: "An agency is expensive",
          body: "Thousands a month for help simply isn't an option for a small business.",
        },
      ],
    },
    how: {
      kicker: "How it works",
      title: "From idea to post in three steps",
      subtitle: "No technical skills required.",
      steps: [
        {
          title: "Describe your business",
          body: "Tell us what you do, your tone, and who you talk to. Just once.",
        },
        {
          title: "Pick what to make",
          body: "Campaign, offer, tip or behind-the-scenes — choose and we suggest the rest.",
        },
        {
          title: "Copy & post",
          body: "Get finished copy and an image tailored to your brand. Paste and publish.",
        },
      ],
    },
    features: {
      kicker: "Features",
      title: "Built around your business",
      items: [
        {
          title: "A brand profile that remembers you",
          body: "We learn your tone, colours and message, so every post feels like you.",
        },
        {
          title: "Ideas so you never face a blank page",
          body: "Get fresh suggestions for what to post — matched to your industry and season.",
        },
        {
          title: "Norwegian & English",
          body: "Create content in both languages with one click. Perfect for local and global reach.",
        },
        {
          title: "Use your own photos",
          body: "Upload product shots and we'll compose posts that look professional.",
        },
      ],
    },
    pricing: {
      kicker: "Pricing",
      title: "Simple and predictable",
      price: "From 99 kr",
      period: "/month",
      note: "Final pricing set at launch. Join early for a launch deal.",
      bullets: [
        "Unlimited content ideas",
        "Posts in Norwegian and English",
        "Your own photos and brand",
        "Cancel anytime",
      ],
      cta: "Get early access",
    },
    waitlist: {
      kicker: "Waitlist",
      title: "Join the early access",
      subtitle:
        "We let new users in gradually. Sign up to be among the first.",
      name: "Name",
      namePlaceholder: "Jane Doe",
      email: "Email",
      emailPlaceholder: "jane@yourbusiness.com",
      submit: "Get early access",
      submitting: "Sending …",
      successTitle: "You're on the list! 🎉",
      successBody:
        "Thanks! We'll email you as soon as you can get started.",
      errorGeneric: "Something went wrong. Please try again in a moment.",
      errorEmail: "Please enter a valid email address.",
      privacy: "We only send relevant launch updates. No spam.",
    },
    footer: {
      tagline: "Ready-to-post social content — built for small businesses.",
      rights: "All rights reserved.",
      madeWith: "Made in Norway",
    },
  },
};
