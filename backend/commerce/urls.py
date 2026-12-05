from django.urls import path
from .views import (
    CartAPIView,
    CategoryListView,
    HomeFeedView,
    OrderCreateView,
    OrderDetailView,
    PaymobWebhookView,
    PortfolioDetailView,
    PortfolioListView,
    ProductDetailView,
    ProductListView,
    ProjectInquiryCreateView,
)

urlpatterns = [
    path("home/", HomeFeedView.as_view(), name="api-home"),
    path("portfolio/", PortfolioListView.as_view(), name="api-portfolio-list"),
    path("portfolio/<slug:slug>/", PortfolioDetailView.as_view(), name="api-portfolio-detail"),
    path("categories/", CategoryListView.as_view(), name="api-category-list"),
    path("products/", ProductListView.as_view(), name="api-product-list"),
    path("products/<slug:slug>/", ProductDetailView.as_view(), name="api-product-detail"),
    path("cart/", CartAPIView.as_view(), name="api-cart"),
    path("orders/", OrderCreateView.as_view(), name="api-order-create"),
    path("orders/<str:order_number>/", OrderDetailView.as_view(), name="api-order-detail"),
    path("webhooks/paymob/", PaymobWebhookView.as_view(), name="api-paymob-webhook"),
    path("inquiries/", ProjectInquiryCreateView.as_view(), name="api-inquiry-list-create"),
]
