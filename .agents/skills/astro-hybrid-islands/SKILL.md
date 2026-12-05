---
name: astro-hybrid-islands
description: Defines frontend architecture rules for the Astro + Tailwind CSS storefront, including hybrid rendering, Astro Islands with Nano Stores, image optimization, and dual conversion flows.
---

# Astro Frontend & Islands Architecture

## Rendering Strategy
- Keep editorial pages, portfolio case studies, and category listings **statically generated** for instant load times.
- Fetch live stock, cart state, and checkout mutations via client-side islands or on-demand SSR routes (`export const prerender = false`).

## Interactive Islands (Preact or React + Nano Stores)
Only hydrate JavaScript where interactivity is required (`client:load` or `client:visible`):
1. `CartDrawer.tsx`: Slide-out cart synced with `/api/v1/cart/` and shared via a Nano Store (`$cart`).
2. `CollectionFilter.tsx`: Instant filtering by room, category, color, and ready-to-ship vs. made-to-order.
3. `VariantSelector.tsx`: Color/size swatch picker + optional **"Personalize with Child's Name"** text input when `allow_custom_name` is true.
4. `QuoteRequestModal.tsx`: Dual-purpose lead form on Dream Bedroom, Playhouse, and Commercial pages that:
   - Submits a `POST` request to `/api/v1/inquiries/`.
   - Offers a one-click **Send to WhatsApp** button pre-filled with the project summary directed to `+201003415551`.

## Routing & i18n
- Use Astro's built-in i18n routing with `/en/` and `/ar/` prefixes.
- Set `<html lang={lang} dir={lang === 'ar' ? 'rtl' : 'ltr'}>` in the base layout.

## Performance & Media
- Render large project albums (e.g., 15–50 photos) using lazy-loaded WebP thumbnails (`loading="lazy"`) with a lightweight lightbox modal.
- Never fetch full-resolution unresized originals in grid views.