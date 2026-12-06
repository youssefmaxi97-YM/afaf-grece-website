import { defineConfig } from "astro/config";
import node from "@astrojs/node";
import preact from "@astrojs/preact";
import tailwind from "@astrojs/tailwind";

const BACKEND_ORIGIN = process.env.BACKEND_ORIGIN || "http://127.0.0.1:8000";
const IS_GITHUB_PAGES = process.env.GITHUB_PAGES === "true";

export default defineConfig({
  output: "static",
  ...(IS_GITHUB_PAGES
    ? {
        site: "https://youssefmaxi97-ym.github.io",
        base: "/afaf-grece-website",
      }
    : {
        adapter: node({
          mode: "standalone",
        }),
      }),
  integrations: [
    preact({ compat: true }),
    tailwind({ applyBaseStyles: false }),
  ],
  i18n: {
    defaultLocale: "en",
    locales: ["en", "ar"],
    routing: {
      prefixDefaultLocale: true,
      redirectToDefaultLocale: false,
    },
  },
  server: {
    host: "0.0.0.0",
    port: 4321,
    allowedHosts: true,
  },
  vite: {
    server: {
      proxy: {
        "/api": {
          target: BACKEND_ORIGIN,
          changeOrigin: true,
        },
        "/media": {
          target: BACKEND_ORIGIN,
          changeOrigin: true,
        },
        "/cms": {
          target: BACKEND_ORIGIN,
          changeOrigin: true,
        },
      },
    },
  },
});
