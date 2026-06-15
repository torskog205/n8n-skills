import type { PostExample } from "@/lib/i18n";

export type Category = "cafe" | "salon" | "gym";

// Warm, light duotone "photos" so the page stays calm — no dark/neon imagery.
// These stand in for the business's own uploaded photo.
const PHOTO: Record<
  Category,
  { from: string; to: string; icon: JSX.Element }
> = {
  cafe: {
    from: "#EFD9C6",
    to: "#E3BFA3",
    icon: (
      <path d="M4 8h13v3a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V8Zm13 0h2.5a2.5 2.5 0 0 1 0 5H17M6 3v2M10 3v2M14 3v2" />
    ),
  },
  salon: {
    from: "#F1DFDC",
    to: "#E4C2BE",
    icon: (
      <>
        <circle cx="6" cy="6" r="3" />
        <circle cx="6" cy="18" r="3" />
        <path d="M8.5 7.5 20 18M8.5 16.5 20 6" />
      </>
    ),
  },
  gym: {
    from: "#E9E2D7",
    to: "#D7C7B3",
    icon: (
      <path d="M6.5 6.5v11M3.5 9v6M17.5 6.5v11M20.5 9v6M6.5 12h11" />
    ),
  },
};

export function PhotoPlaceholder({
  category,
  className = "",
}: {
  category: Category;
  className?: string;
}) {
  const c = PHOTO[category];
  return (
    <div
      className={`relative aspect-square w-full ${className}`}
      style={{
        backgroundImage: `linear-gradient(135deg, ${c.from} 0%, ${c.to} 100%)`,
      }}
      aria-hidden="true"
    >
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="white"
        strokeWidth={1.4}
        strokeLinecap="round"
        strokeLinejoin="round"
        className="absolute left-1/2 top-1/2 h-14 w-14 -translate-x-1/2 -translate-y-1/2 opacity-80"
      >
        {c.icon}
      </svg>
    </div>
  );
}

export default function PostCard({
  post,
  category,
  className = "",
}: {
  post: PostExample;
  category: Category;
  className?: string;
}) {
  const initials = post.business
    .split(" ")
    .map((w) => w[0])
    .slice(0, 2)
    .join("");

  return (
    <div className={`overflow-hidden bg-white ${className}`}>
      {/* header */}
      <div className="flex items-center gap-2.5 px-3.5 py-3">
        <div className="flex h-8 w-8 items-center justify-center rounded-full bg-accent-soft text-xs font-bold text-accent">
          {initials}
        </div>
        <div className="leading-tight">
          <p className="text-sm font-semibold text-stone-900">
            {post.business}
          </p>
          <p className="text-xs text-stone-400">{post.handle}</p>
        </div>
      </div>

      {/* photo */}
      <PhotoPlaceholder category={category} />

      {/* actions + caption */}
      <div className="px-3.5 py-3">
        <div className="flex items-center gap-4 text-stone-700">
          <HeartIcon />
          <CommentIcon />
          <ShareIcon />
        </div>
        <p className="mt-2.5 text-sm leading-relaxed text-stone-700">
          <span className="font-semibold text-stone-900">{post.handle} </span>
          {post.caption}
        </p>
      </div>
    </div>
  );
}

function HeartIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.6}
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-5 w-5"
      aria-hidden="true"
    >
      <path d="M19 14c1.5-1.5 3-3.2 3-5.5A3.5 3.5 0 0 0 18.5 5 4 4 0 0 0 12 6.5 4 4 0 0 0 5.5 5 3.5 3.5 0 0 0 2 8.5C2 10.8 3.5 12.5 5 14l7 7 7-7Z" />
    </svg>
  );
}

function CommentIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.6}
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-5 w-5"
      aria-hidden="true"
    >
      <path d="M21 11.5a8.38 8.38 0 0 1-8.5 8.5 8.5 8.5 0 0 1-3.8-.9L3 21l1.9-5.7A8.38 8.38 0 0 1 4 11.5 8.5 8.5 0 0 1 12.5 3 8.38 8.38 0 0 1 21 11.5Z" />
    </svg>
  );
}

function ShareIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.6}
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-5 w-5"
      aria-hidden="true"
    >
      <path d="m22 2-7 20-4-9-9-4 20-7Z" />
    </svg>
  );
}
