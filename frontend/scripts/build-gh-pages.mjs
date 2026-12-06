import { execSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const FRONTEND_DIR = path.resolve(import.meta.dirname, "..");
const REPO_ROOT = path.resolve(FRONTEND_DIR, "..");
const PAGES_DIR = path.join(FRONTEND_DIR, "src", "pages");
const DIST_DIR = path.join(FRONTEND_DIR, "dist");
const BACKEND_MEDIA_DIR = path.join(REPO_ROOT, "backend", "media");
const BASE_PATH = "/afaf-grece-website";

const STASH_DIR = path.join(FRONTEND_DIR, ".gh-pages-stash");
const API_DIR = path.join(PAGES_DIR, "api");
const MEDIA_DIR = path.join(PAGES_DIR, "media");
const ROOT_INDEX = path.join(PAGES_DIR, "index.astro");
const STASHED_INDEX = path.join(STASH_DIR, "index.astro");

function moveIfExists(src, dest) {
  if (fs.existsSync(src)) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.renameSync(src, dest);
  }
}

function walkFiles(dir, exts, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkFiles(full, exts, out);
    } else if (exts.some((ext) => entry.name.endsWith(ext))) {
      out.push(full);
    }
  }
  return out;
}

try {
  // 1. Temporarily stash SSR-only routes for pure-static GitHub Pages build
  fs.rmSync(STASH_DIR, { recursive: true, force: true });
  moveIfExists(API_DIR, path.join(STASH_DIR, "api"));
  moveIfExists(MEDIA_DIR, path.join(STASH_DIR, "media"));
  moveIfExists(ROOT_INDEX, STASHED_INDEX);

  fs.writeFileSync(
    ROOT_INDEX,
    `---\n---\n<!doctype html>\n<html lang="en">\n<head>\n  <meta charset="utf-8" />\n  <meta http-equiv="refresh" content="0; url=${BASE_PATH}/en/" />\n  <title>Afaf Grece</title>\n</head>\n<body>\n  <script>window.location.replace("${BASE_PATH}/en/");</script>\n</body>\n</html>\n`
  );

  // 2. Build static Astro bundle
  execSync("npx astro build", {
    cwd: FRONTEND_DIR,
    stdio: "inherit",
    env: { ...process.env, GITHUB_PAGES: "true" },
  });

  // 3. Copy generated Wagtail WebP media into dist/media/
  if (fs.existsSync(BACKEND_MEDIA_DIR)) {
    fs.cpSync(BACKEND_MEDIA_DIR, path.join(DIST_DIR, "media"), { recursive: true });
  }

  // 4. Prefix root-relative /en/, /ar/, /media/ paths with /afaf-grece-website/
  const files = walkFiles(DIST_DIR, [".html", ".js", ".css"]);
  for (const file of files) {
    const original = fs.readFileSync(file, "utf8");
    const updated = original
      .replace(/(["'`])\/(en|ar)(\/[^"'`]*|["'`])/g, (_, q, lang, rest) => {
        if (rest === q) return `${q}${BASE_PATH}/${lang}/${q}`;
        return `${q}${BASE_PATH}/${lang}${rest}`;
      })
      .replace(/(["'`])\/media\//g, `$1${BASE_PATH}/media/`)
      .replace(/url\(\/(en|ar|media)\//g, `url(${BASE_PATH}/$1/`);

    if (updated !== original) {
      fs.writeFileSync(file, updated, "utf8");
    }
  }

  fs.writeFileSync(path.join(DIST_DIR, ".nojekyll"), "");
  console.log("Static GitHub Pages bundle built cleanly in frontend/dist/");
} finally {
  // Always restore SSR routes so local/production Node builds remain untouched
  fs.rmSync(ROOT_INDEX, { force: true });
  moveIfExists(STASHED_INDEX, ROOT_INDEX);
  moveIfExists(path.join(STASH_DIR, "api"), API_DIR);
  moveIfExists(path.join(STASH_DIR, "media"), MEDIA_DIR);
  fs.rmSync(STASH_DIR, { recursive: true, force: true });
}
