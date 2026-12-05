from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from .models import Category, Order, Product, ProductVariant, ProjectInquiry


class CategoryViewSet(SnippetViewSet):
    model = Category
    icon = "tag"
    menu_label = "Categories"
    list_display = ["name", "room_scope", "locale"]
    list_filter = ["room_scope", "locale"]
    search_fields = ["name", "slug"]


class ProductViewSet(SnippetViewSet):
    model = Product
    icon = "pick"
    menu_label = "Furniture Products"
    list_display = ["name", "category", "is_made_to_order", "lead_time_weeks", "locale"]
    list_filter = ["is_made_to_order", "category", "locale"]
    search_fields = ["name", "slug", "short_tagline"]


class ProductVariantViewSet(SnippetViewSet):
    model = ProductVariant
    icon = "sliders"
    menu_label = "SKU Variants"
    list_display = ["sku", "product", "color", "size", "price_egp", "stock_qty", "allow_custom_name"]
    list_filter = ["allow_custom_name", "color"]
    search_fields = ["sku", "color", "material_fabric"]


class OrderViewSet(SnippetViewSet):
    model = Order
    icon = "doc-full-inverse"
    menu_label = "Orders"
    list_display = ["order_number", "customer_name", "payment_method", "status", "subtotal_egp", "created_at"]
    list_filter = ["status", "payment_method", "governorate"]
    search_fields = ["order_number", "customer_name", "customer_phone", "paymob_order_id"]


class ProjectInquiryViewSet(SnippetViewSet):
    model = ProjectInquiry
    icon = "mail"
    menu_label = "Project Inquiries"
    list_display = ["project_type", "client_name", "location", "phone", "preferred_theme", "created_at"]
    list_filter = ["project_type"]
    search_fields = ["client_name", "location", "phone", "preferred_theme", "child_name"]


class AfafCommerceGroup(SnippetViewSetGroup):
    menu_label = "Shop & Inquiries"
    menu_icon = "folder-open-inverse"
    menu_order = 200
    items = (
        CategoryViewSet,
        ProductViewSet,
        ProductVariantViewSet,
        OrderViewSet,
        ProjectInquiryViewSet,
    )


register_snippet(AfafCommerceGroup)
