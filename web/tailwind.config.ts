import type { Config } from "tailwindcss";

// Brand tokens locked to values in ../README.md and Cadastre_Prototype.
// If you're tempted to add a colour that isn't here, resist — it'll drift
// the design. Fetch the token from the source of truth instead.
const config: Config = {
  content: ["./app/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Surfaces
        cream: "#F6F3EC",
        card: "#FFFDF8",
        note: "#F4F0E5",
        canvas: "#FBF9F3",

        // Ink
        ink: {
          DEFAULT: "#201E1A",
          secondary: "#5C564A",
          muted: "#8B8272",
          faint: "#A79E8C",
          soft: "#6B6455",
        },

        // Rules
        rule: {
          DEFAULT: "#DDD6C6",
          soft: "#EEE9DC",
          hair: "#E7E1D2",
          stronger: "#C9C1AE",
        },

        // Brand
        brand: {
          DEFAULT: "#B5432A",
          dark: "#8C3220",
          rose: "#C8907F",
          coral: "#D96A4E",
        },

        // Risk tiers
        risk: {
          low: "#7FA98F",
          med: "#D9A23F",
          high: "#D96A4E",
          "high-alt": "#A63325",
        },

        // Flag semantics
        flag: {
          ok: "#2E5641",
          warn: "#B07A2A",
          high: "#A63325",
        },

        // Owner-type map fills
        owner: {
          fiz: "#EAE3D2",
          "fiz-line": "#C9C1AE",
          jur: "#D3B078",
          "jur-line": "#B08E52",
          drj: "#AEBBAA",
          "drj-line": "#8FA08D",
          sel: "#E9BFB2",
        },
      },
      fontFamily: {
        // Wired up via next/font in app/layout.tsx — CSS variables set globally.
        display: ["var(--font-display)", "sans-serif"],
        sans: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      fontSize: {
        // A restrained scale keyed to the brief. Not the Tailwind default.
        micro: ["11px", { lineHeight: "1.4" }],
        meta: ["12px", { lineHeight: "1.4" }],
        data: ["13px", { lineHeight: "1.45" }],
        base: ["15px", { lineHeight: "1.5" }],
        lede: ["18px", { lineHeight: "1.5" }],
        h2: ["19px", { lineHeight: "1.2", letterSpacing: "0.02em" }],
        h1: ["34px", { lineHeight: "1.1" }],
        hero: ["56px", { lineHeight: "1.05", letterSpacing: "-0.01em" }],
        score: ["64px", { lineHeight: "1" }],
      },
      boxShadow: {
        // Neo-brutalist hard drop — no blur.
        brutal: "4px 4px 0 rgba(32,30,26,0.9)",
      },
      keyframes: {
        fadeUp: {
          from: { opacity: "0", transform: "translateY(14px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
        spin: {
          to: { transform: "rotate(360deg)" },
        },
        blink: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.25" },
        },
      },
      animation: {
        fadeUp: "fadeUp 0.5s ease both",
        "spin-slow": "spin 0.7s linear infinite",
        blink: "blink 1.2s infinite",
      },
      backgroundImage: {
        // Faint 56px grid used on the Search screen.
        "brand-grid": `
          repeating-linear-gradient(0deg, rgba(181,67,42,0.035) 0, rgba(181,67,42,0.035) 1px, transparent 1px, transparent 56px),
          repeating-linear-gradient(90deg, rgba(181,67,42,0.035) 0, rgba(181,67,42,0.035) 1px, transparent 1px, transparent 56px)
        `,
      },
    },
  },
  plugins: [],
};

export default config;
