---
name: wagtail-drf-commerce
description: Governs the Django, Wagtail CMS, and Django REST Framework (DRF) backend architecture for Afaf Grece, covering portfolio pages, furniture products, orders, project inquiries, and payment webhooks.
---

# Wagtail + DRF Backend Architecture

## Content vs. Commerce Split
Keep all administration inside **Wagtail Admin** so the client never has to use raw Django Admin:
1. **Wagtail Pages (`StreamField`)** for editorial & portfolio content:
   - `HomePage` (Hero slider, Featured Collections, Shoppable Room Lookbook, Trust Strip)
   - `RoomProjectPage` (Dream Bedrooms — theme tags, gallery, "Shop This Room" product relations)
   - `PlayhousePage` (Garden Playhouses — size packages S/M/L, gallery)
   - `CommercialCaseStudyPage` (B2B venues like Candy Land / beauty rooms — client, location, gallery)
2. **Django Models registered via Wagtail `SnippetViewSet` / `ModelViewSet`**:
   - `Category`, `Product` (base description, dimensions, care guide, lead_time_weeks, is_made_to_order)
   - `ProductVariant` (color, material/fabric, size, price_egp, stock_qty, sku, allow_custom_name)
   - `Order` & `OrderItem` (supports `custom_name_text` per item for personalized furniture)
   - `ProjectInquiry` (project_type, dimensions_sqm, location, preferred_theme, child_name, target_date, phone, notes)

## API Conventions (DRF)
- Prefix all custom endpoints with `/api/v1/` (e.g., `/api/v1/products/`, `/api/v1/cart/`, `/api/v1/inquiries/`).
- Expose Wagtail pages via Wagtail API v2 (`/api/v2/pages/`).
- Always serialize Wagtail images as structured objects containing `url`, `alt`, `width`, `height`, and a WebP rendition URL.

## Payment & Order Rules
- Support three payment methods on `Order`: `PAYMOB_CARD`, `COD`, and `DEPOSIT_50_PERCENT` (Bank Transfer / InstaPay for custom-made furniture).
- **Security:** Never mark an order as `PAID` from a frontend callback. Always verify the Paymob HMAC signature inside a dedicated Django webhook endpoint before updating order status.

## Localization & Media
- Use `wagtail-localize` for `en` and `ar` translations.
- Configure `django-storages` with AWS S3 or Cloudflare R2 for production media; never commit uploaded media files to Git.