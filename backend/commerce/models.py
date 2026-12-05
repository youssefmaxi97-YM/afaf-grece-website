import uuid
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils.crypto import get_random_string
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.models import Orderable, TranslatableMixin


phone_validator = RegexValidator(
    regex=r"^\+?[0-9\s\-]{8,20}$",
    message="Enter a valid phone number (8–20 digits).",
)


class Category(TranslatableMixin, models.Model):
    class RoomScope(models.TextChoices):
        BEDROOM = "BEDROOM", "Dream Bedrooms"
        PLAYHOUSE = "PLAYHOUSE", "Garden Playhouses"
        COMMERCIAL = "COMMERCIAL", "Commercial Spaces"
        DECOR = "DECOR", "Lighting & Accents"

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140)
    room_scope = models.CharField(
        max_length=32, choices=RoomScope.choices, default=RoomScope.BEDROOM
    )
    description = models.TextField(blank=True)
    hero_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("room_scope"),
        FieldPanel("description"),
        FieldPanel("hero_image"),
    ]

    class Meta(TranslatableMixin.Meta):
        verbose_name_plural = "Categories"
        constraints = [
            models.UniqueConstraint(
                fields=["locale", "slug"], name="unique_category_locale_slug"
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.locale.language_code})"


class Product(TranslatableMixin, ClusterableModel):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200)
    short_tagline = models.CharField(max_length=240, blank=True)
    base_description = models.TextField()
    dimensions = models.CharField(
        max_length=180, help_text="e.g., L 235 × W 145 × H 195 cm"
    )
    care_guide = models.TextField(blank=True)
    lead_time_weeks = models.PositiveSmallIntegerField(default=4)
    is_made_to_order = models.BooleanField(default=True)
    featured_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("category"),
                FieldPanel("name"),
                FieldPanel("slug"),
                FieldPanel("short_tagline"),
                FieldPanel("featured_image"),
            ],
            heading="Product Identity",
        ),
        MultiFieldPanel(
            [
                FieldPanel("base_description"),
                FieldPanel("dimensions"),
                FieldPanel("care_guide"),
                FieldPanel("lead_time_weeks"),
                FieldPanel("is_made_to_order"),
            ],
            heading="Craftsmanship & Lead Time",
        ),
        InlinePanel("gallery_images", label="Product Gallery"),
        InlinePanel("variants", label="SKU Variants & Pricing"),
    ]

    class Meta(TranslatableMixin.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["locale", "slug"], name="unique_product_locale_slug"
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.locale.language_code})"


class ProductGalleryImage(Orderable):
    product = ParentalKey(
        Product, on_delete=models.CASCADE, related_name="gallery_images"
    )
    image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.CASCADE, related_name="+"
    )
    alt_text = models.CharField(max_length=200, blank=True)
    panels = [FieldPanel("image"), FieldPanel("alt_text")]


class ProductVariant(Orderable):
    product = ParentalKey(Product, on_delete=models.CASCADE, related_name="variants")
    sku = models.CharField(max_length=64, unique=True)
    color = models.CharField(max_length=80)
    color_hex = models.CharField(max_length=7, default="#E8C5C5")
    material_fabric = models.CharField(max_length=140)
    size = models.CharField(max_length=80, default="Standard (120×200 cm)")
    price_egp = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    stock_qty = models.PositiveIntegerField(default=0)
    allow_custom_name = models.BooleanField(
        default=False,
        help_text="Enables the 'Personalize with Child's Name' field on the storefront.",
    )

    panels = [
        FieldPanel("product"),
        FieldPanel("sku"),
        FieldPanel("color"),
        FieldPanel("color_hex"),
        FieldPanel("material_fabric"),
        FieldPanel("size"),
        FieldPanel("price_egp"),
        FieldPanel("stock_qty"),
        FieldPanel("allow_custom_name"),
    ]

    def __str__(self) -> str:
        return f"{self.product.name} — {self.color} / {self.size} ({self.sku})"


class Cart(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Cart {self.id}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    custom_name_text = models.CharField(max_length=80, blank=True)

    def __str__(self) -> str:
        return f"{self.quantity}x {self.variant.sku}"


class Order(ClusterableModel):
    class PaymentMethod(models.TextChoices):
        PAYMOB_CARD = "PAYMOB_CARD", "Paymob Online Card"
        COD = "COD", "Cash on Delivery"
        DEPOSIT_50_PERCENT = (
            "DEPOSIT_50_PERCENT",
            "50% Deposit (Bank Transfer / InstaPay)",
        )

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending Payment"
        AWAITING_DEPOSIT = "AWAITING_DEPOSIT", "Awaiting 50% Deposit Confirmation"
        PAID = "PAID", "Paid"
        IN_PRODUCTION = "IN_PRODUCTION", "In Bespoke Production"
        COMPLETED = "COMPLETED", "Delivered"
        CANCELLED = "CANCELLED", "Cancelled"

    order_number = models.CharField(max_length=32, unique=True, editable=False)
    customer_name = models.CharField(max_length=160)
    customer_email = models.EmailField(blank=True)
    customer_phone = models.CharField(max_length=32, validators=[phone_validator])
    shipping_address = models.TextField()
    governorate = models.CharField(max_length=80, default="Cairo")
    payment_method = models.CharField(
        max_length=32,
        choices=PaymentMethod.choices,
        default=PaymentMethod.DEPOSIT_50_PERCENT,
    )
    status = models.CharField(
        max_length=32, choices=Status.choices, default=Status.PENDING
    )
    subtotal_egp = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    amount_due_now_egp = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    paymob_order_id = models.CharField(max_length=80, blank=True, db_index=True)
    paymob_transaction_id = models.CharField(max_length=80, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("customer_name"),
                FieldPanel("customer_email"),
                FieldPanel("customer_phone"),
                FieldPanel("governorate"),
                FieldPanel("shipping_address"),
            ],
            heading="Customer & Delivery",
        ),
        MultiFieldPanel(
            [
                FieldPanel("payment_method"),
                FieldPanel("status"),
                FieldPanel("subtotal_egp"),
                FieldPanel("amount_due_now_egp"),
                FieldPanel("paymob_order_id"),
                FieldPanel("paymob_transaction_id"),
                FieldPanel("notes"),
            ],
            heading="Payment & Fulfillment",
        ),
        InlinePanel("items", label="Order Items"),
    ]

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"AG-{get_random_string(8, '0123456789ABCDEF')}"
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.order_number} — {self.customer_name} ({self.status})"


class OrderItem(Orderable):
    order = ParentalKey(Order, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey(
        ProductVariant, on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price_egp = models.DecimalField(max_digits=12, decimal_places=2)
    custom_name_text = models.CharField(max_length=80, blank=True)

    panels = [
        FieldPanel("variant"),
        FieldPanel("quantity"),
        FieldPanel("unit_price_egp"),
        FieldPanel("custom_name_text"),
    ]

    def clean(self):
        if self.quantity is not None and self.quantity < 1:
            raise ValidationError({"quantity": "Quantity must be at least 1."})

    def __str__(self) -> str:
        return f"{self.quantity}x {self.variant.sku} ({self.order.order_number})"


class ProjectInquiry(models.Model):
    class ProjectType(models.TextChoices):
        DREAM_BEDROOM = "DREAM_BEDROOM", "Dream Bedroom"
        GARDEN_PLAYHOUSE = "GARDEN_PLAYHOUSE", "Garden Playhouse"
        COMMERCIAL_SPACE = "COMMERCIAL_SPACE", "Commercial Space"
        BESPOKE_FURNITURE = "BESPOKE_FURNITURE", "Bespoke Furniture Suite"

    project_type = models.CharField(max_length=32, choices=ProjectType.choices)
    client_name = models.CharField(max_length=160, blank=True)
    dimensions_sqm = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("1.0"))],
    )
    location = models.CharField(max_length=200)
    preferred_theme = models.CharField(max_length=180, blank=True)
    child_name = models.CharField(max_length=120, blank=True)
    target_date = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=32, validators=[phone_validator])
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("project_type"),
                FieldPanel("client_name"),
                FieldPanel("phone"),
                FieldPanel("location"),
            ],
            heading="Lead Contact",
        ),
        MultiFieldPanel(
            [
                FieldPanel("dimensions_sqm"),
                FieldPanel("preferred_theme"),
                FieldPanel("child_name"),
                FieldPanel("target_date"),
                FieldPanel("notes"),
            ],
            heading="Project Brief",
        ),
    ]

    class Meta:
        verbose_name_plural = "Project Inquiries"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_project_type_display()} — {self.location} ({self.phone})"
