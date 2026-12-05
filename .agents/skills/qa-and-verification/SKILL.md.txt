---
name: qa-and-verification
description: Runs backend unit tests, frontend type/build checks, and live browser visual & RTL audits before completing any feature. Use after implementing or modifying code; do not use during initial planning.
---

# Testing, QA & Verification Protocol

Never mark a feature complete until all relevant checks below pass.

## 1. Backend Verification (Django / Wagtail / DRF)
- Run `pytest` inside `backend/` after any model, serializer, or view change.
- **Required Test Coverage:**
  - Every `/api/v1/` endpoint returns expected status codes and JSON shape.
  - `Order` creation rejects negative quantities and preserves `custom_name_text`.
  - Paymob webhook tests verify both valid and invalid HMAC signatures (never mark an order `PAID` on an invalid signature).
  - `ProjectInquiry` validation rejects missing phone numbers or invalid project types.
- Run `python manage.py makemigrations --check --dry-run` to ensure no unmigrated model changes are left behind.

## 2. Frontend Verification (Astro / TypeScript)
- Run `npx astro check` and `npm run build` inside `frontend/` to catch TypeScript errors, broken imports, or invalid static paths.
- Verify no raw `pl-`, `pr-`, `ml-`, `mr-`, `text-left`, or `text-right` Tailwind classes were introduced (must use logical properties for RTL).

## 3. Live Browser & Visual QA
When building or modifying UI pages/islands, start both dev servers and use the browser tool to verify:
- **Zero Console Errors:** No 404s, hydration mismatches, or CORS failures.
- **Responsive Check:** Inspect at desktop (`1440px`) and mobile (`390px`) viewports; confirm no horizontal overflow.
- **Bilingual RTL Check:** Switch to `/ar/` and verify layout mirroring, Arabic font rendering, and readable button contrast.
- **Interactive Flows:** Test adding a personalized item to the Cart Drawer and submitting the Quote Request modal.