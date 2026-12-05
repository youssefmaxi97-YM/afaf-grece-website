from decimal import Decimal
from django.conf import settings
from django.core.management import call_command
import pytest
from rest_framework.test import APIClient

from commerce.models import Order, ProductVariant, ProjectInquiry
from commerce.paymob import compute_paymob_hmac


@pytest.fixture
def seeded_db(db):
    call_command("seed_afaf_data")
    return db


@pytest.fixture
def api_client():
    return APIClient()


def test_all_v1_and_v2_read_endpoints_return_expected_shape(seeded_db, api_client):
    # /api/v1/home/ (EN and AR)
    res_en = api_client.get("/api/v1/home/?lang=en")
    assert res_en.status_code == 200
    body_en = res_en.json()
    assert body_en["language"] == "en"
    assert len(body_en["projects"]["rooms"]) >= 1
    assert len(body_en["projects"]["playhouses"]) >= 1
    assert len(body_en["projects"]["commercial"]) >= 1
    assert len(body_en["featured_products"]) >= 4

    # Verify structured image rendition fields (url, alt, width, height, webp_url)
    cover = body_en["projects"]["rooms"][0]["cover_image"]
    assert {"url", "alt", "width", "height", "webp_url"} <= set(cover.keys())
    assert cover["webp_url"].endswith(".webp")

    res_ar = api_client.get("/api/v1/home/?lang=ar")
    assert res_ar.status_code == 200
    assert res_ar.json()["language"] == "ar"

    # /api/v1/portfolio/ and detail slugs
    for slug, expected_kind in [
        ("barbie-dream-bedroom", "room"),
        ("lailas-garden-playhouse", "playhouse"),
        ("candy-land-commercial-venue", "commercial"),
    ]:
        detail = api_client.get(f"/api/v1/portfolio/{slug}/?lang=en")
        assert detail.status_code == 200
        assert detail.json()["project_kind"] == expected_kind

    # /api/v1/categories/ and /api/v1/products/
    cats = api_client.get("/api/v1/categories/?lang=en")
    assert cats.status_code == 200
    assert len(cats.json()) == 4

    prods = api_client.get("/api/v1/products/?lang=en")
    assert prods.status_code == 200
    slugs = {p["slug"] for p in prods.json()}
    assert "cinderella-carriage-bed" in slugs

    prod_detail = api_client.get("/api/v1/products/cinderella-carriage-bed/?lang=en")
    assert prod_detail.status_code == 200
    assert prod_detail.json()["has_custom_name_option"] is True

    # Wagtail API v2 /api/v2/pages/
    v2_res = api_client.get("/api/v2/pages/")
    assert v2_res.status_code == 200
    assert v2_res.json()["meta"]["total_count"] >= 8


def test_cart_and_order_preserve_custom_name_and_reject_negative_quantity(seeded_db, api_client):
    carriage_variant = ProductVariant.objects.get(sku="AG-CCB-BLUSH")
    assert carriage_variant.allow_custom_name is True

    # Add personalized item to cart
    cart_res = api_client.post(
        "/api/v1/cart/",
        {
            "variant_id": carriage_variant.id,
            "quantity": 1,
            "custom_name_text": "Princess Laila",
        },
        format="json",
    )
    assert cart_res.status_code == 201
    cart_data = cart_res.json()
    assert cart_data["items"][0]["custom_name_text"] == "Princess Laila"

    # Reject negative or zero quantity on Order creation
    bad_order = api_client.post(
        "/api/v1/orders/",
        {
            "customer_name": "Nadia Hassan",
            "customer_phone": "+201001234567",
            "shipping_address": "Villa 14, Mivida, New Cairo",
            "governorate": "Cairo",
            "payment_method": "DEPOSIT_50_PERCENT",
            "items": [
                {
                    "variant_id": carriage_variant.id,
                    "quantity": -2,
                    "custom_name_text": "Laila",
                }
            ],
        },
        format="json",
    )
    assert bad_order.status_code == 400

    # Valid Order preserves custom_name_text and computes 50% deposit
    good_order = api_client.post(
        "/api/v1/orders/",
        {
            "customer_name": "Nadia Hassan",
            "customer_email": "nadia@example.com",
            "customer_phone": "+201001234567",
            "shipping_address": "Villa 14, Mivida, New Cairo",
            "governorate": "Cairo",
            "payment_method": "DEPOSIT_50_PERCENT",
            "cart_id": cart_data["id"],
            "items": [
                {
                    "variant_id": carriage_variant.id,
                    "quantity": 1,
                    "custom_name_text": "Princess Laila",
                }
            ],
        },
        format="json",
    )
    assert good_order.status_code == 201
    order_json = good_order.json()
    assert order_json["status"] == Order.Status.AWAITING_DEPOSIT
    assert Decimal(order_json["subtotal_egp"]) == Decimal("98000.00")
    assert Decimal(order_json["amount_due_now_egp"]) == Decimal("49000.00")
    assert order_json["order_items"][0]["custom_name_text"] == "Princess Laila"


def test_paymob_webhook_hmac_verification_security(seeded_db, api_client):
    variant = ProductVariant.objects.get(sku="AG-BSV-ROSE")
    order_res = api_client.post(
        "/api/v1/orders/",
        {
            "customer_name": "Salma Adel",
            "customer_phone": "+201009876543",
            "shipping_address": "Katameya Heights, New Cairo",
            "governorate": "Cairo",
            "payment_method": "PAYMOB_CARD",
            "items": [{"variant_id": variant.id, "quantity": 1, "custom_name_text": "Tia"}],
        },
        format="json",
    )
    assert order_res.status_code == 201
    order = Order.objects.get(order_number=order_res.json()["order_number"])
    assert order.status == Order.Status.PENDING

    tx_obj = {
        "id": 99887766,
        "pending": False,
        "amount_cents": 4450000,
        "success": True,
        "is_auth": False,
        "is_capture": False,
        "is_standalone_payment": True,
        "is_voided": False,
        "is_refunded": False,
        "is_3d_secure": True,
        "integration_id": 441122,
        "has_parent_transaction": False,
        "order": {
            "id": order.paymob_order_id,
            "merchant_order_id": order.order_number,
        },
        "created_at": "2026-12-05T15:30:00.000000",
        "currency": "EGP",
        "source_data": {
            "pan": "2346",
            "type": "card",
            "sub_type": "MasterCard",
        },
        "error_occured": False,
        "owner": 102030,
    }

    # 1. Invalid HMAC MUST be rejected (403) and NEVER mark order PAID
    tampered_res = api_client.post(
        "/api/v1/webhooks/paymob/?hmac=deadbeefinvalidhmac",
        {"obj": tx_obj},
        format="json",
    )
    assert tampered_res.status_code == 403
    order.refresh_from_db()
    assert order.status == Order.Status.PENDING

    # 2. Valid HMAC marks order PAID and records transaction ID
    valid_hmac = compute_paymob_hmac(tx_obj, settings.PAYMOB_HMAC_SECRET)
    valid_res = api_client.post(
        f"/api/v1/webhooks/paymob/?hmac={valid_hmac}",
        {"obj": tx_obj},
        format="json",
    )
    assert valid_res.status_code == 200
    order.refresh_from_db()
    assert order.status == Order.Status.PAID
    assert order.paymob_transaction_id == "99887766"


def test_project_inquiry_validation_rejects_missing_phone_or_invalid_type(db, api_client):
    # Missing phone
    missing_phone = api_client.post(
        "/api/v1/inquiries/",
        {
            "project_type": "DREAM_BEDROOM",
            "location": "Mivida, New Cairo",
            "phone": "",
        },
        format="json",
    )
    assert missing_phone.status_code == 400
    assert "phone" in missing_phone.json()

    # Invalid project_type
    invalid_type = api_client.post(
        "/api/v1/inquiries/",
        {
            "project_type": "SPACE_STATION",
            "location": "Mivida, New Cairo",
            "phone": "+201003415551",
        },
        format="json",
    )
    assert invalid_type.status_code == 400
    assert "project_type" in invalid_type.json()

    # Valid ProjectInquiry succeeds
    valid = api_client.post(
        "/api/v1/inquiries/",
        {
            "project_type": "GARDEN_PLAYHOUSE",
            "client_name": "Mariam El-Sayed",
            "dimensions_sqm": "8.5",
            "location": "Mivida Boulevard, Fifth Settlement",
            "preferred_theme": "Signature Courtyard Villa (M)",
            "child_name": "Laila",
            "phone": "+20 100 341 5551",
            "notes": "Looking to install before spring.",
        },
        format="json",
    )
    assert valid.status_code == 201
    assert ProjectInquiry.objects.count() == 1
