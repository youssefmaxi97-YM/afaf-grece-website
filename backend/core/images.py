from typing import Any, Optional
from rest_framework import serializers


def serialize_wagtail_image(
    image: Any,
    alt_override: str = "",
    webp_spec: str = "width-1400|format-webp",
    thumb_spec: str = "fill-720x540|format-webp",
) -> Optional[dict[str, Any]]:
    """Serialize a Wagtail Image into {url, alt, width, height, webp_url, thumb_webp_url}."""
    if not image:
        return None
    try:
        webp_rendition = image.get_rendition(webp_spec)
        thumb_rendition = image.get_rendition(thumb_spec)
        return {
            "id": image.id,
            "url": image.file.url,
            "alt": alt_override or image.title or "Afaf Grece Interior Architecture",
            "width": webp_rendition.width,
            "height": webp_rendition.height,
            "webp_url": webp_rendition.url,
            "thumb_webp_url": thumb_rendition.url,
        }
    except Exception:
        return {
            "id": getattr(image, "id", None),
            "url": getattr(image.file, "url", ""),
            "alt": alt_override or getattr(image, "title", "Afaf Grece Interior Architecture"),
            "width": getattr(image, "width", 1200),
            "height": getattr(image, "height", 900),
            "webp_url": getattr(image.file, "url", ""),
            "thumb_webp_url": getattr(image.file, "url", ""),
        }


class StructuredWagtailImageField(serializers.Field):
    """DRF / Wagtail API v2 serializer field outputting structured WebP image metadata."""

    def to_representation(self, value: Any) -> Optional[dict[str, Any]]:
        return serialize_wagtail_image(value)
