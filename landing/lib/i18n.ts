export type Lang = "no" | "en";

export type PostExample = {
  business: string;
  handle: string;
  caption: string;
};

export type Dictionary = {
  nav: { cta: string };
  hero: {
    pill: string;
    title: string;
    subtitle: string;
    cta: string;
    ctaNote: string;
    post: PostExample;
  };
  problem: {
    title: string;
    items: { title: string; body: string }[];
  };
  how: {
    kicker: string;
    title: string;
    steps: { title: string; body: string }[];
  };
  cases: {
    kicker: string;
    title: string;
    subtitle: string;
    // Order matches the fixed categories: cafe, salon, gym.
    items: PostExample[];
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
  trust: {
    madeInNorway: string;
    founderQuote: string;
    founderName: string;
    founderRole: string;
    // Uses {count}.
    waitlistLabel: string;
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
    madeWith: string;
  };
};

export const dictionaries: Record<Lang, Dictionary> = {
  no: {
    nav: { cta: "Få tidlig tilgang" },
    hero: {
      pill: "Norsk-laget · Tidlig tilgang åpen",
      title: "Proft innhold til sosiale medier — på minutter",
      subtitle:
        "Vi forteller deg hva du skal poste, og lager innlegget av dine egne bilder.",
      cta: "Få tidlig tilgang",
      ctaNote: "Gratis å bli med. Ingen binding.",
      post: {
        business: "Kafé Nord",
        handle: "@kafenord",
        caption:
          "Nytrukket kaffe og varme kanelsnurrer rett fra ovnen ☕ Vi åpner 07.30 — stikk innom før jobben!",
      },
    },
    problem: {
      title: "Kjenner du deg igjen?",
      items: [
        {
          title: "Du vet ikke hva du skal poste",
          body: "Det blanke arket stopper deg hver gang.",
        },
        {
          title: "Du har ikke tid",
          body: "Drift og kunder kommer først. Innleggene blir liggende.",
        },
        {
          title: "Byrå er dyrt",
          body: "Tusenvis i måneden er ikke aktuelt for en liten bedrift.",
        },
      ],
    },
    how: {
      kicker: "Slik fungerer det",
      title: "Tre enkle steg",
      steps: [
        {
          title: "Beskriv bedriften din",
          body: "Fortell kort hva du driver med og hvem du snakker til. Bare én gang.",
        },
        {
          title: "Få ferdige forslag",
          body: "Du får en strøm av idéer tilpasset bedriften din — alltid noe å poste.",
        },
        {
          title: "Kopier og post",
          body: "Velg et bilde, få ferdig tekst, lim inn og publiser.",
        },
      ],
    },
    cases: {
      kicker: "Eksempler",
      title: "Funker for din bedrift",
      subtitle: "Ekte eksempler på innlegg laget for vanlige norske bedrifter.",
      items: [
        {
          business: "Kafé Nord",
          handle: "@kafenord",
          caption:
            "Frisk morgenkaffe og nystekte boller 🥐 Ukens favoritt: kardemommesnurr. Vi sees i baren!",
        },
        {
          business: "Salong Eva",
          handle: "@salongeva",
          caption:
            "Ny uke, ny stil 💇‍♀️ Vi har noen ledige timer på torsdag. Book i lenken i bio!",
        },
        {
          business: "Nord Trening",
          handle: "@nordtrening",
          caption:
            "Mandagsmotivasjon 💪 Ny uke, nye mål. Drop-in er alltid åpent — vi sees på matta!",
        },
      ],
    },
    pricing: {
      kicker: "Pris",
      title: "Enkel og forutsigbar pris",
      price: "Fra 99 kr",
      period: "/måned",
      note: "Endelig pris settes ved lansering. Bli med tidlig for lansertilbud.",
      bullets: [
        "Ubegrenset med innholdsforslag",
        "Lag innlegg fra dine egne bilder",
        "Norsk og engelsk",
        "Si opp når du vil",
      ],
      cta: "Få tidlig tilgang",
    },
    trust: {
      madeInNorway: "Laget i Norge",
      founderQuote:
        "Hei, jeg heter Mari, og jeg lagde dette fordi jeg så hvor mye små bedrifter strever med å poste jevnlig. Det skal være enkelt — også for deg som ikke er teknisk.",
      founderName: "Mari Haugen",
      founderRole: "Gründer",
      waitlistLabel: "{count} bedrifter står allerede på ventelisten",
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
      tagline: "Proft innhold til sosiale medier — laget for små bedrifter.",
      madeWith: "Laget i Norge",
    },
  },
  en: {
    nav: { cta: "Get early access" },
    hero: {
      pill: "Made in Norway · Early access open",
      title: "Professional social content — in minutes",
      subtitle:
        "We tell you what to post, and create the post from your own photos.",
      cta: "Get early access",
      ctaNote: "Free to join. No commitment.",
      post: {
        business: "Kafé Nord",
        handle: "@kafenord",
        caption:
          "Freshly brewed coffee and warm cinnamon buns straight from the oven ☕ We open at 7:30 — pop in before work!",
      },
    },
    problem: {
      title: "Sound familiar?",
      items: [
        {
          title: "You don't know what to post",
          body: "The blank page stops you every single time.",
        },
        {
          title: "You don't have time",
          body: "Running the business comes first. Posts get left behind.",
        },
        {
          title: "An agency is expensive",
          body: "Thousands a month simply isn't an option for a small business.",
        },
      ],
    },
    how: {
      kicker: "How it works",
      title: "Three simple steps",
      steps: [
        {
          title: "Describe your business",
          body: "Tell us briefly what you do and who you talk to. Just once.",
        },
        {
          title: "Get ready-made suggestions",
          body: "A steady feed of ideas tailored to your business — always something to post.",
        },
        {
          title: "Copy & post",
          body: "Pick a photo, get finished copy, paste and publish.",
        },
      ],
    },
    cases: {
      kicker: "Examples",
      title: "Works for your business",
      subtitle: "Real examples of posts made for everyday small businesses.",
      items: [
        {
          business: "Kafé Nord",
          handle: "@kafenord",
          caption:
            "Fresh morning coffee and just-baked buns 🥐 This week's favourite: cardamom swirl. See you at the bar!",
        },
        {
          business: "Salong Eva",
          handle: "@salongeva",
          caption:
            "New week, new look 💇‍♀️ We've got a few open slots on Thursday. Book via the link in bio!",
        },
        {
          business: "Nord Trening",
          handle: "@nordtrening",
          caption:
            "Monday motivation 💪 New week, new goals. Drop-in is always open — see you on the mat!",
        },
      ],
    },
    pricing: {
      kicker: "Pricing",
      title: "Simple, predictable pricing",
      price: "From 99 kr",
      period: "/month",
      note: "Final pricing set at launch. Join early for a launch deal.",
      bullets: [
        "Unlimited content suggestions",
        "Create posts from your own photos",
        "Norwegian and English",
        "Cancel anytime",
      ],
      cta: "Get early access",
    },
    trust: {
      madeInNorway: "Made in Norway",
      founderQuote:
        "Hi, I'm Mari, and I built this because I saw how much small businesses struggle to post consistently. It should be easy — even if you're not technical.",
      founderName: "Mari Haugen",
      founderRole: "Founder",
      waitlistLabel: "{count} businesses already on the waitlist",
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
      successBody: "Thanks! We'll email you as soon as you can get started.",
      errorGeneric: "Something went wrong. Please try again in a moment.",
      errorEmail: "Please enter a valid email address.",
      privacy: "We only send relevant launch updates. No spam.",
    },
    footer: {
      tagline: "Professional social content — built for small businesses.",
      madeWith: "Made in Norway",
    },
  },
};
