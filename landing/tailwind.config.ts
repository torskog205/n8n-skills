import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // One warm accent colour (soft terracotta) — calm, friendly, trustworthy.
        accent: {
          DEFAULT: "#C2694C",
          hover: "#A8543B",
          soft: "#F7EBE4",
        },
        // Warm off-white paper background for the Scandinavian-clean feel.
        paper: "#FCFAF7",
      },
      fontFamily: {
        sans: ["var(--font-inter)", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        // Soft, warm, subtle — no harsh dark drop shadows.
        soft: "0 4px 24px -8px rgba(120, 78, 56, 0.14)",
        card: "0 1px 3px rgba(60, 45, 38, 0.06), 0 8px 28px -16px rgba(120, 78, 56, 0.18)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.6s ease-out both",
      },
    },
  },
  plugins: [],
};

export default config;
