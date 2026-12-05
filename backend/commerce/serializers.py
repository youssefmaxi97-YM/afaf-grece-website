from decimal import Decimal
from typing import Any
from rest_framework import serializers

from core.images import serialize_wagtail_image
from .models import (
    Cart,
    CartItem,
    Category,
    Order,
    OrderItem,
    Product,
    ProductGalleryImage,
    ProductVariant,
    ProjectInquiry,
)


class CategorySerializer(serializers.ModelSerializer):
    hero_image = serializers.SerializerMethodField()
    language = serializers.CharField(source="locale.language_code", read_only=True)

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "room_scope",
            "description",
            "hero_image",
            "language",
        ]

    def get_hero_image(self, obj: Category) -> Any:
        return serialize_wagtail_image(obj.hero_image, alt_override=obj.name)


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "sku",
            "color",
            "color_hex",
            "material_fabric",
            "size",
            "price_egp",
            "stock_qty",
            "allow_custom_name",
        ]


class ProductGalleryImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductGalleryImage
        fields = ["id", "alt_text", "image"]

    def get_image(self, obj: ProductGalleryImage) -> Any:
        return serialize_wagtail_image(obj.image, alt_override=obj.alt_text)


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    featured_image = serializers.SerializerMethodField()
    gallery_images = ProductGalleryImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    starting_price_egp = serializers.SerializerMethodField()
    has_custom_name_option = serializers.SerializerMethodField()
    language = serializers.CharField(source="locale.language_code", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "short_tagline",
            "base_description",
            "dimensions",
            "care_guide",
            "lead_time_weeks",
            "is_made_to_order",
            "featured_image",
            "gallery_images",
            "variants",
            "starting_price_egp",
            "has_custom_name_option",
            "category",
            "language",
        ]

    def get_featured_image(self, obj: Product) -> Any:
        return serialize_wagtail_image(obj.featured_image, alt_override=obj.name)

    def get_starting_price_egp(self, obj: Product) -> str:
        prices = [v.price_egp for v in obj.variants.all()]
        return str(min(prices)) if prices else "0.00"

    def get_has_custom_name_option(self, obj: Product) -> bool:
        return any(v.allow_custom_name for v in obj.variants.all())


class CartItemSerializer(serializers.ModelSerializer):
    variant = ProductVariantSerializer(read_only=True)
    variant_id = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.select_related("product"),
        source="variant",
        write_only=True,
    )
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    product_slug = serializers.CharField(source="variant.product.slug", read_only=True)
    is_made_to_order = serializers.BooleanField(
        source="variant.product.is_made_to_order", read_only=True
    )
    lead_time_weeks = serializers.IntegerField(
        source="variant.product.lead_time_weeks", read_only=True
    )
    image = serializers.SerializerMethodField()
    line_total_egp = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "variant",
            "variant_id",
            "product_name",
            "product_slug",
            "is_made_to_order",
            "lead_time_weeks",
            "image",
            "quantity",
            "custom_name_text",
            "line_total_egp",
        ]

    def validate_quantity(self, value: int) -> int:
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value

    def get_image(self, obj: CartItem) -> Any:
        return serialize_wagtail_image(
            obj.variant.product.featured_image, alt_override=obj.variant.product.name
        )

    def get_line_total_egp(self, obj: CartItem) -> str:
        return str((obj.variant.price_egp * obj.quantity).quantize(Decimal("0.01")))


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    subtotal_egp = serializers.SerializerMethodField()
    has_made_to_order = serializers.SerializerMethodField()
    total_quantity = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ["id", "items", "subtotal_egp", "has_made_to_order", "total_quantity"]

    def get_subtotal_egp(self, obj: Cart) -> str:
        total = sum(
            (item.variant.price_egp * item.quantity for item in obj.items.all()),
            Decimal("0.00"),
        )
        return str(total.quantize(Decimal("0.01")))

    def get_has_made_to_order(self, obj: Cart) -> bool:
        return any(item.variant.product.is_made_to_order for item in obj.items.all())

    def get_total_quantity(self, obj: Cart) -> int:
        return sum(item.quantity for item in obj.items.all())


class OrderItemInputSerializer(serializers.Serializer):
    variant_id = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.select_related("product"),
        source="variant",
    )
    quantity = serializers.IntegerField()
    custom_name_text = serializers.CharField(
        max_length=80, required=False, allow_blank=True, default=""
    )

    def validate_quantity(self, value: int) -> int:
        if value < 1:
            raise serializers.ValidationError("Quantity must be a positive integer (>= 1).")
        return value

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        variant: ProductVariant = attrs["variant"]
        custom_name = (attrs.get("custom_name_text") or "").strip()
        if custom_name and not variant.allow_custom_name:
            raise serializers.ValidationError(
                {"custom_name_text": "This variant does not support custom name personalization."}
            )
        attrs["custom_name_text"] = custom_name
        return attrs


class OrderItemReadSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="variant.sku", read_only=True)
    product_name = serializers.CharField(source="variant.product.name", read_only=True)
    color = serializers.CharField(source="variant.color", read_only=True)
    size = serializers.CharField(source="variant.size", read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "sku",
            "product_name",
            "color",
            "size",
            "quantity",
            "unit_price_egp",
            "custom_name_text",
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemInputSerializer(many=True, write_only=True)
    order_items = OrderItemReadSerializer(source="items", many=True, read_only=True)
    cart_id = serializers.UUIDField(required=False, write_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "customer_name",
            "customer_email",
            "customer_phone",
            "shipping_address",
            "governorate",
            "payment_method",
            "status",
            "subtotal_egp",
            "amount_due_now_egp",
            "paymob_order_id",
            "notes",
            "items",
            "order_items",
            "cart_id",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "order_number",
            "status",
            "subtotal_egp",
            "amount_due_now_egp",
            "paymob_order_id",
            "created_at",
        ]

    def validate_items(self, value: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not value:
            raise serializers.ValidationError("At least one order item is required.")
        return value

    def validate_customer_phone(self, value: str) -> str:
        cleaned = (value or "").strip()
        if not cleaned:
            raise serializers.ValidationError("Phone number is required.")
        return cleaned

    def create(self, validated_data: dict[str, Any]) -> Order:
        items_data = validated_data.pop("items")
        cart_id = validated_data.pop("cart_id", None)

        subtotal = sum(
            (item["variant"].price_egp * item["quantity"] for item in items_data),
            Decimal("0.00"),
        ).quantize(Decimal("0.01"))

        payment_method = validated_data.get(
            "payment_method", Order.PaymentMethod.DEPOSIT_50_PERCENT
        )
        if payment_method == Order.PaymentMethod.DEPOSIT_50_PERCENT:
            amount_due_now = (subtotal * Decimal("0.50")).quantize(Decimal("0.01"))
            initial_status = Order.Status.AWAITING_DEPOSIT
        else:
            amount_due_now = subtotal
            initial_status = Order.Status.PENDING

        order = Order(
            **validated_data,
            subtotal_egp=subtotal,
            amount_due_now_egp=amount_due_now,
            status=initial_status,
        )
        order.save()
        if payment_method == Order.PaymentMethod.PAYMOB_CARD and not order.paymob_order_id:
            order.paymob_order_id = f"PM-{order.id}"
            order.save(update_fields=["paymob_order_id"])

        for idx, item_data in enumerate(items_data):
            variant: ProductVariant = item_data["variant"]
            OrderItem.objects.create(
                order=order,
                sort_order=idx,
                variant=variant,
                quantity=item_data["quantity"],
                unit_price_egp=variant.price_egp,
                custom_name_text=item_data.get("custom_name_text", ""),
            )

        if cart_id:
            Cart.objects.filter(id=cart_id).delete()

        return order


class ProjectInquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectInquiry
        fields = [
            "id",
            "project_type",
            "client_name",
            "dimensions_sqm",
            "location",
            "preferred_theme",
            "child_name",
            "target_date",
            "phone",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_phone(self, value: str) -> str:
        cleaned = (value or "").strip()
        if not cleaned:
            raise serializers.ValidationError("Phone number is required.")
        return cleaned
