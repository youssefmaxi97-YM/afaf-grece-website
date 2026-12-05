from typing import Any
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from wagtail.models import Locale

from core.images import serialize_wagtail_image
from portfolio.models import (
    CommercialCaseStudyPage,
    HomePage,
    PlayhousePage,
    RoomProjectPage,
)
from .models import (
    Cart,
    CartItem,
    Category,
    Order,
    Product,
    ProjectInquiry,
)
from .paymob import verify_paymob_hmac
from .serializers import (
    CartItemSerializer,
    CartSerializer,
    CategorySerializer,
    OrderCreateSerializer,
    ProductSerializer,
    ProjectInquirySerializer,
)


def _get_locale(request: Request) -> Locale:
    lang = (request.query_params.get("lang") or "en").lower()
    if lang not in ("en", "ar"):
        lang = "en"
    locale = Locale.objects.filter(language_code=lang).first()
    if locale:
        return locale
    return Locale.get_default()


def _serialize_editorial_stream(stream_value: Any) -> list[dict[str, Any]]:
    blocks_out: list[dict[str, Any]] = []
    for block in stream_value:
        if block.block_type == "rich_paragraph":
            blocks_out.append({"type": "rich_paragraph", "html": str(block.value)})
        elif block.block_type == "pull_quote":
            blocks_out.append(
                {
                    "type": "pull_quote",
                    "quote": block.value.get("quote", ""),
                    "attribution": block.value.get("attribution", ""),
                }
            )
        elif block.block_type == "full_bleed_image":
            blocks_out.append(
                {
                    "type": "full_bleed_image",
                    "image": serialize_wagtail_image(
                        block.value.get("image"),
                        alt_override=block.value.get("caption", ""),
                    ),
                    "caption": block.value.get("caption", ""),
                }
            )
    return blocks_out


def _serialize_room_page(page: RoomProjectPage, detail: bool = False) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": page.id,
        "project_kind": "room",
        "title": page.title,
        "slug": page.slug,
        "subtitle": page.subtitle,
        "theme_tags": page.theme_tags or [],
        "client_story_label": page.client_story_label,
        "dimensions_sqm": str(page.dimensions_sqm) if page.dimensions_sqm else None,
        "location": page.location,
        "cover_image": serialize_wagtail_image(page.cover_image, alt_override=page.title),
        "language": page.locale.language_code,
    }
    if detail:
        data["body"] = _serialize_editorial_stream(page.body)
        data["gallery_images"] = [
            {
                "id": item.id,
                "caption": item.caption,
                "image": serialize_wagtail_image(item.image, alt_override=item.caption or page.title),
            }
            for item in page.gallery_images.select_related("image").all()
        ]
        shoppable = []
        for rel in page.shoppable_products.select_related("product", "product__featured_image", "product__category", "product__locale").prefetch_related("product__variants").all():
            shoppable.append(
                {
                    "placement_note": rel.placement_note,
                    "product": ProductSerializer(rel.product).data,
                }
            )
        data["shoppable_products"] = shoppable
    return data


def _serialize_playhouse_page(page: PlayhousePage, detail: bool = False) -> dict[str, Any]:
    packages = []
    for block in page.size_packages:
        val = block.value
        packages.append(
            {
                "size_code": val.get("size_code"),
                "name": val.get("name"),
                "dimensions": val.get("dimensions"),
                "starting_price_egp": str(val.get("starting_price_egp")),
                "lead_time_weeks": val.get("lead_time_weeks"),
                "highlights": list(val.get("highlights", [])),
            }
        )
    data: dict[str, Any] = {
        "id": page.id,
        "project_kind": "playhouse",
        "title": page.title,
        "slug": page.slug,
        "subtitle": page.subtitle,
        "architectural_style": page.architectural_style,
        "weatherproofing_spec": page.weatherproofing_spec,
        "cover_image": serialize_wagtail_image(page.cover_image, alt_override=page.title),
        "size_packages": packages,
        "language": page.locale.language_code,
    }
    if detail:
        data["body"] = _serialize_editorial_stream(page.body)
        data["gallery_images"] = [
            {
                "id": item.id,
                "caption": item.caption,
                "image": serialize_wagtail_image(item.image, alt_override=item.caption or page.title),
            }
            for item in page.gallery_images.select_related("image").all()
        ]
    return data


def _serialize_commercial_page(page: CommercialCaseStudyPage, detail: bool = False) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": page.id,
        "project_kind": "commercial",
        "title": page.title,
        "slug": page.slug,
        "client_name": page.client_name,
        "location": page.location,
        "venue_category": page.venue_category,
        "area_sqm": str(page.area_sqm) if page.area_sqm else None,
        "completion_year": page.completion_year,
        "scope_summary": page.scope_summary,
        "cover_image": serialize_wagtail_image(page.cover_image, alt_override=page.title),
        "language": page.locale.language_code,
    }
    if detail:
        data["body"] = _serialize_editorial_stream(page.body)
        data["gallery_images"] = [
            {
                "id": item.id,
                "caption": item.caption,
                "image": serialize_wagtail_image(item.image, alt_override=item.caption or page.title),
            }
            for item in page.gallery_images.select_related("image").all()
        ]
    return data


class HomeFeedView(APIView):
    def get(self, request: Request) -> Response:
        locale = _get_locale(request)
        home = HomePage.objects.live().filter(locale=locale).first()
        if not home:
            home = HomePage.objects.live().first()

        featured_collections = []
        lookbooks = []
        trust_strip = []

        if home:
            for blk in home.featured_collections:
                v = blk.value
                featured_collections.append(
                    {
                        "title": v.get("title"),
                        "subtitle": v.get("subtitle"),
                        "category_slug": v.get("category_slug"),
                        "image": serialize_wagtail_image(v.get("image"), alt_override=v.get("title", "")),
                        "link_url": v.get("link_url"),
                    }
                )
            for blk in home.shoppable_lookbooks:
                v = blk.value
                hotspots = [
                    {
                        "product_slug": h.get("product_slug"),
                        "label": h.get("label"),
                        "price_egp": str(h.get("price_egp")),
                        "x_percent": h.get("x_percent"),
                        "y_percent": h.get("y_percent"),
                    }
                    for h in v.get("hotspots", [])
                ]
                lookbooks.append(
                    {
                        "room_title": v.get("room_title"),
                        "caption": v.get("caption"),
                        "room_image": serialize_wagtail_image(
                            v.get("room_image"), alt_override=v.get("room_title", "")
                        ),
                        "project_url": v.get("project_url"),
                        "hotspots": hotspots,
                    }
                )
            for blk in home.trust_strip:
                v = blk.value
                trust_strip.append({"value": v.get("value"), "label": v.get("label")})

        rooms = [
            _serialize_room_page(p)
            for p in RoomProjectPage.objects.live().filter(locale=locale).select_related("cover_image", "locale")
        ]
        playhouses = [
            _serialize_playhouse_page(p)
            for p in PlayhousePage.objects.live().filter(locale=locale).select_related("cover_image", "locale")
        ]
        commercial = [
            _serialize_commercial_page(p)
            for p in CommercialCaseStudyPage.objects.live().filter(locale=locale).select_related("cover_image", "locale")
        ]
        products = ProductSerializer(
            Product.objects.filter(locale=locale)
            .select_related("category", "category__locale", "featured_image", "locale")
            .prefetch_related("variants", "gallery_images__image"),
            many=True,
        ).data

        return Response(
            {
                "language": locale.language_code,
                "hero": {
                    "tagline": home.hero_tagline if home else "From Concept to Reality — Dream Spaces & Bespoke Furniture",
                    "primary_cta_label": home.primary_cta_label if home else "Explore Projects",
                    "secondary_cta_label": home.secondary_cta_label if home else "Shop Furniture",
                    "studio_location_badge": home.studio_location_badge if home else "Mivida Compound, Fifth Settlement",
                },
                "trust_strip": trust_strip,
                "featured_collections": featured_collections,
                "shoppable_lookbooks": lookbooks,
                "projects": {
                    "rooms": rooms,
                    "playhouses": playhouses,
                    "commercial": commercial,
                },
                "featured_products": products,
            }
        )


class PortfolioListView(APIView):
    def get(self, request: Request) -> Response:
        locale = _get_locale(request)
        kind_filter = (request.query_params.get("type") or "").lower()

        results: list[dict[str, Any]] = []
        if kind_filter in ("", "room", "rooms"):
            for p in RoomProjectPage.objects.live().filter(locale=locale).select_related("cover_image", "locale"):
                results.append(_serialize_room_page(p))
        if kind_filter in ("", "playhouse", "playhouses"):
            for p in PlayhousePage.objects.live().filter(locale=locale).select_related("cover_image", "locale"):
                results.append(_serialize_playhouse_page(p))
        if kind_filter in ("", "commercial"):
            for p in CommercialCaseStudyPage.objects.live().filter(locale=locale).select_related("cover_image", "locale"):
                results.append(_serialize_commercial_page(p))

        return Response({"language": locale.language_code, "count": len(results), "results": results})


class PortfolioDetailView(APIView):
    def get(self, request: Request, slug: str) -> Response:
        locale = _get_locale(request)

        room = RoomProjectPage.objects.live().filter(locale=locale, slug=slug).first()
        if room:
            return Response(_serialize_room_page(room, detail=True))

        playhouse = PlayhousePage.objects.live().filter(locale=locale, slug=slug).first()
        if playhouse:
            return Response(_serialize_playhouse_page(playhouse, detail=True))

        commercial = CommercialCaseStudyPage.objects.live().filter(locale=locale, slug=slug).first()
        if commercial:
            return Response(_serialize_commercial_page(commercial, detail=True))

        return Response({"detail": "Project not found."}, status=status.HTTP_404_NOT_FOUND)


class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        locale = _get_locale(self.request)
        return Category.objects.filter(locale=locale).select_related("hero_image", "locale")


class ProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        locale = _get_locale(self.request)
        qs = (
            Product.objects.filter(locale=locale)
            .select_related("category", "category__locale", "featured_image", "locale")
            .prefetch_related("variants", "gallery_images__image")
            .distinct()
        )
        category_slug = self.request.query_params.get("category")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)

        room_scope = self.request.query_params.get("room")
        if room_scope:
            qs = qs.filter(category__room_scope__iexact=room_scope)

        color = self.request.query_params.get("color")
        if color:
            qs = qs.filter(variants__color__icontains=color)

        made_to_order = self.request.query_params.get("made_to_order")
        if made_to_order in ("true", "1"):
            qs = qs.filter(is_made_to_order=True)
        elif made_to_order in ("false", "0"):
            qs = qs.filter(is_made_to_order=False)

        return qs


class ProductDetailView(APIView):
    def get(self, request: Request, slug: str) -> Response:
        locale = _get_locale(request)
        product = (
            Product.objects.filter(locale=locale, slug=slug)
            .select_related("category", "category__locale", "featured_image", "locale")
            .prefetch_related("variants", "gallery_images__image")
            .first()
        )
        if not product:
            product = (
                Product.objects.filter(slug=slug)
                .select_related("category", "category__locale", "featured_image", "locale")
                .prefetch_related("variants", "gallery_images__image")
                .first()
            )
        if not product:
            return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ProductSerializer(product).data)


class CartAPIView(APIView):
    """Manage customer shopping cart via X-Cart-ID header or cart_id query/body parameter."""

    def _resolve_cart(self, request: Request, create_if_missing: bool = True) -> Cart | None:
        raw_id = (
            request.headers.get("X-Cart-ID")
            or request.query_params.get("cart_id")
            or (request.data.get("cart_id") if isinstance(request.data, dict) else None)
        )
        if raw_id:
            try:
                cart = Cart.objects.prefetch_related(
                    "items__variant__product__featured_image"
                ).filter(id=raw_id).first()
                if cart:
                    return cart
            except Exception:
                pass
        if create_if_missing:
            return Cart.objects.create()
        return None

    def get(self, request: Request) -> Response:
        cart = self._resolve_cart(request, create_if_missing=True)
        return Response(CartSerializer(cart).data)

    @transaction.atomic
    def post(self, request: Request) -> Response:
        cart = self._resolve_cart(request, create_if_missing=True)
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        variant = serializer.validated_data["variant"]
        quantity = serializer.validated_data["quantity"]
        custom_name = (serializer.validated_data.get("custom_name_text") or "").strip()

        if custom_name and not variant.allow_custom_name:
            return Response(
                {"custom_name_text": ["This variant does not support custom name personalization."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        existing = CartItem.objects.filter(
            cart=cart, variant=variant, custom_name_text=custom_name
        ).first()
        if existing:
            existing.quantity += quantity
            existing.save(update_fields=["quantity"])
        else:
            CartItem.objects.create(
                cart=cart,
                variant=variant,
                quantity=quantity,
                custom_name_text=custom_name,
            )

        cart.refresh_from_db()
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def patch(self, request: Request) -> Response:
        cart = self._resolve_cart(request, create_if_missing=False)
        if not cart:
            return Response({"detail": "Cart not found."}, status=status.HTTP_404_NOT_FOUND)
        item_id = request.data.get("item_id")
        quantity = int(request.data.get("quantity", 1))
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        if quantity < 1:
            item.delete()
        else:
            item.quantity = quantity
            item.save(update_fields=["quantity"])
        cart.refresh_from_db()
        return Response(CartSerializer(cart).data)

    @transaction.atomic
    def delete(self, request: Request) -> Response:
        cart = self._resolve_cart(request, create_if_missing=False)
        if not cart:
            return Response({"detail": "Cart not found."}, status=status.HTTP_404_NOT_FOUND)
        item_id = request.query_params.get("item_id") or (
            request.data.get("item_id") if isinstance(request.data, dict) else None
        )
        if item_id:
            CartItem.objects.filter(id=item_id, cart=cart).delete()
        else:
            cart.items.all().delete()
        cart.refresh_from_db()
        return Response(CartSerializer(cart).data)


class OrderCreateView(generics.CreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderCreateSerializer


class OrderDetailView(generics.RetrieveAPIView):
    queryset = Order.objects.prefetch_related("items__variant__product")
    serializer_class = OrderCreateSerializer
    lookup_field = "order_number"


class PaymobWebhookView(APIView):
    """Dedicated Paymob server-to-server webhook verifying HMAC-SHA512 before marking PAID."""

    authentication_classes: list[Any] = []
    permission_classes: list[Any] = []

    @transaction.atomic
    def post(self, request: Request) -> Response:
        provided_hmac = (
            request.query_params.get("hmac")
            or request.headers.get("X-Paymob-Hmac")
            or ""
        )
        payload = request.data if isinstance(request.data, dict) else {}
        transaction_obj = payload.get("obj") if isinstance(payload.get("obj"), dict) else payload

        if not verify_paymob_hmac(
            transaction_obj, provided_hmac, settings.PAYMOB_HMAC_SECRET
        ):
            return Response(
                {"detail": "Invalid Paymob HMAC signature."},
                status=status.HTTP_403_FORBIDDEN,
            )

        paymob_order_id = ""
        nested_order = transaction_obj.get("order")
        if isinstance(nested_order, dict) and nested_order.get("id") is not None:
            paymob_order_id = str(nested_order["id"])

        merchant_order_number = ""
        if isinstance(nested_order, dict) and nested_order.get("merchant_order_id"):
            merchant_order_number = str(nested_order["merchant_order_id"])

        order = None
        if paymob_order_id:
            order = Order.objects.select_for_update().filter(paymob_order_id=paymob_order_id).first()
        if not order and merchant_order_number:
            order = Order.objects.select_for_update().filter(order_number=merchant_order_number).first()

        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        is_success = str(transaction_obj.get("success", "")).lower() == "true"
        is_pending = str(transaction_obj.get("pending", "")).lower() == "true"
        is_error = str(transaction_obj.get("error_occured", "")).lower() == "true"

        if is_success and not is_pending and not is_error:
            order.status = Order.Status.PAID
            order.paymob_transaction_id = str(transaction_obj.get("id", ""))
            order.save(update_fields=["status", "paymob_transaction_id"])

        return Response(
            {
                "order_number": order.order_number,
                "status": order.status,
            },
            status=status.HTTP_200_OK,
        )


class ProjectInquiryCreateView(generics.ListCreateAPIView):
    queryset = ProjectInquiry.objects.all()
    serializer_class = ProjectInquirySerializer
