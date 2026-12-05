---
name: afaf-brand-design
description: Enforces the Afaf Grece visual identity, Ferm Living-inspired editorial layout, soft pinkish-neutral color palette, typography, and bilingual EN/AR (LTR/RTL) UI rules across all frontend components.
---

# Afaf Grece Brand & Design System

## Core Aesthetic
- **Editorial Luxury Canvas:** Follow a Ferm Living–inspired layout with generous whitespace, large full-bleed photography, clean grids, and minimal borders.
- **Color Discipline:** Afaf Grece's projects (Barbie bedrooms, garden playhouses, Candy Land venues) are already vibrantly colored. **Never** use hot pink, neon, or saturated colors for page backgrounds or large UI surfaces. Keep the UI soft so the photography stands out.

## Color Tokens (Tailwind CSS)
- `--bg-canvas`: `#FCF8F7` (Warm Blush White — primary page background)
- `--bg-surface`: `#F3EAE4` (Soft Cream — cards, drawers, subtle section dividers)
- `--brand-blush`: `#E8C5C5` (Muted Blush — hover states, soft badges)
- `--brand-rose`: `#D8A7A7` (Dusty Rose — borders, secondary accents)
- `--brand-accent`: `#9E6B6B` (Deep Terracotta Rose — primary CTA buttons, active links)
- `--brand-accent-hover`: `#7A5357` (Warm Mauve — button hover)
- `--text-primary`: `#2E292A` (Warm Charcoal — never use `#000000`)
- `--text-muted`: `#6E6365` (Muted Taupe — captions, metadata)

## Typography
- **English Headings:** `Cormorant Garamond` or `Playfair Display` (editorial serif, light/regular weight).
- **English Body & UI:** `Plus Jakarta Sans` or `DM Sans`.
- **Arabic (RTL):** `Cairo` or `Tajawal` for both headings and body.

## Bilingual & RTL Rules
- Every component MUST support both `dir="ltr"` (English) and `dir="rtl"` (Arabic).
- **Always** use Tailwind logical properties: `ps-`, `pe-`, `ms-`, `me-`, `start-`, `end-`, `text-start`, `text-end`. Never use `pl-`, `pr-`, `ml-`, `mr-`, `text-left`, or `text-right`.
- Mirror directional icons (arrows, chevrons) in RTL using `rtl:rotate-180`.

## Brand Trust Signals
- Highlight the **Mivida Compound (Fifth Settlement)** studio location, **242K+ community**, and **90% recommendation rating** subtly in the homepage trust strip and footer.