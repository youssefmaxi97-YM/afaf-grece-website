/** @type {import('tailwindcss').Config} */
export default {
  content: ["./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}"],
  theme: {
    extend: {
      colors: {
        canvas: "#FCF8F7",
        surface: "#F3EAE4",
        blush: "#E8C5C5",
        rose: "#D8A7A7",
        accent: "#9E6B6B",
        "accent-hover": "#7A5357",
        ink: "#2E292A",
        muted: "#6E6365",
        hero: "#0B0B0D",
      },
      fontFamily: {
        serif: ["'Cormorant Garamond'", "'Cairo'", "Georgia", "serif"],
        sans: ["'Plus Jakarta Sans'", "'Cairo'", "system-ui", "sans-serif"],
        arabic: ["'Cairo'", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 18px 48px -18px rgba(46, 41, 42, 0.09)",
        drawer: "0 24px 64px -12px rgba(46, 41, 42, 0.22)",
      },
    },
  },
  plugins: [],
};
