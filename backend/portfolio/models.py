from django.db import models
from modelcluster.fields import ParentalKey
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.api import APIField
from wagtail.fields import RichTextField, StreamField
from wagtail.images.blocks import ImageChooserBlock
from wagtail.models import Orderable, Page

from core.images import StructuredWagtailImageField, serialize_wagtail_image


class StructuredImageChooserBlock(ImageChooserBlock):
    def get_api_representation(self, value, context=None):
        return serialize_wagtail_image(value)


class HeroSlideBlock(blocks.StructBlock):
    eyebrow = blocks.CharBlock(max_length=120, required=False)
    headline = blocks.CharBlock(max_length=200)
    subheadline = blocks.TextBlock(required=False)
    image = StructuredImageChooserBlock(required=False)
    cta_label = blocks.CharBlock(max_length=80, default="Explore Projects")
    cta_url = blocks.CharBlock(max_length=255, default="/en/projects/")


class FeaturedCollectionBlock(blocks.StructBlock):
    title = blocks.CharBlock(max_length=120)
    subtitle = blocks.CharBlock(max_length=240, required=False)
    category_slug = blocks.CharBlock(max_length=80)
    image = StructuredImageChooserBlock()
    link_url = blocks.CharBlock(max_length=255)


class LookbookHotspotBlock(blocks.StructBlock):
    product_slug = blocks.CharBlock(max_length=120)
    label = blocks.CharBlock(max_length=120)
    price_egp = blocks.DecimalBlock(max_digits=10, decimal_places=2)
    x_percent = blocks.IntegerBlock(min_value=0, max_value=100)
    y_percent = blocks.IntegerBlock(min_value=0, max_value=100)


class ShoppableLookbookBlock(blocks.StructBlock):
    room_title = blocks.CharBlock(max_length=160)
    caption = blocks.TextBlock(required=False)
    room_image = StructuredImageChooserBlock()
    project_url = blocks.CharBlock(max_length=255, required=False)
    hotspots = blocks.ListBlock(LookbookHotspotBlock())


class TrustMetricBlock(blocks.StructBlock):
    value = blocks.CharBlock(max_length=60)
    label = blocks.CharBlock(max_length=160)


class EditorialSectionBlock(blocks.StreamBlock):
    rich_paragraph = blocks.RichTextBlock(features=["bold", "italic", "link", "ul"])
    pull_quote = blocks.StructBlock(
        [
            ("quote", blocks.TextBlock()),
            ("attribution", blocks.CharBlock(max_length=120, required=False)),
        ]
    )
    full_bleed_image = blocks.StructBlock(
        [
            ("image", StructuredImageChooserBlock()),
            ("caption", blocks.CharBlock(max_length=240, required=False)),
        ]
    )


class PlayhouseSizePackageBlock(blocks.StructBlock):
    size_code = blocks.ChoiceBlock(
        choices=[
            ("S", "Small (Petite Garden Villa)"),
            ("M", "Medium (Signature Courtyard House)"),
            ("L", "Large (Grand Two-Story Pavilion)"),
        ]
    )
    name = blocks.CharBlock(max_length=120)
    dimensions = blocks.CharBlock(max_length=120)
    starting_price_egp = blocks.DecimalBlock(max_digits=12, decimal_places=2)
    lead_time_weeks = blocks.IntegerBlock(default=6)
    highlights = blocks.ListBlock(blocks.CharBlock(max_length=200))


class HomePage(Page):
    hero_tagline = models.CharField(
        max_length=255,
        default="From Concept to Reality — Dream Spaces & Bespoke Furniture",
    )
    primary_cta_label = models.CharField(max_length=80, default="Explore Projects")
    secondary_cta_label = models.CharField(max_length=80, default="Shop Furniture")
    studio_location_badge = models.CharField(
        max_length=200,
        default="Mivida Compound, Boulevard, Fifth Settlement, New Cairo",
    )

    hero_slides = StreamField([("slide", HeroSlideBlock())], blank=True, use_json_field=True)
    featured_collections = StreamField(
        [("collection", FeaturedCollectionBlock())], blank=True, use_json_field=True
    )
    shoppable_lookbooks = StreamField(
        [("lookbook", ShoppableLookbookBlock())], blank=True, use_json_field=True
    )
    trust_strip = StreamField(
        [("metric", TrustMetricBlock())], blank=True, use_json_field=True
    )

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("hero_tagline"),
                FieldPanel("primary_cta_label"),
                FieldPanel("secondary_cta_label"),
                FieldPanel("studio_location_badge"),
                FieldPanel("hero_slides"),
            ],
            heading="Signature Hero & Slides",
        ),
        FieldPanel("trust_strip"),
        FieldPanel("featured_collections"),
        FieldPanel("shoppable_lookbooks"),
    ]

    api_fields = [
        APIField("hero_tagline"),
        APIField("primary_cta_label"),
        APIField("secondary_cta_label"),
        APIField("studio_location_badge"),
        APIField("hero_slides"),
        APIField("featured_collections"),
        APIField("shoppable_lookbooks"),
        APIField("trust_strip"),
    ]


class PortfolioIndexPage(Page):
    intro = RichTextField(blank=True)
    subpage_types = [
        "portfolio.RoomProjectPage",
        "portfolio.PlayhousePage",
        "portfolio.CommercialCaseStudyPage",
    ]
    content_panels = Page.content_panels + [FieldPanel("intro")]
    api_fields = [APIField("intro")]


class RoomProjectPage(Page):
    parent_page_types = ["portfolio.PortfolioIndexPage", "portfolio.HomePage"]

    subtitle = models.CharField(max_length=240, blank=True)
    theme_tags = models.JSONField(
        default=list, help_text='List of theme tags, e.g. ["Barbie", "Custom Suite"]'
    )
    client_story_label = models.CharField(max_length=140, blank=True)
    dimensions_sqm = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    location = models.CharField(max_length=160, default="New Cairo, Egypt")
    cover_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    body = StreamField(EditorialSectionBlock(), blank=True, use_json_field=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("subtitle"),
                FieldPanel("theme_tags"),
                FieldPanel("client_story_label"),
                FieldPanel("dimensions_sqm"),
                FieldPanel("location"),
                FieldPanel("cover_image"),
            ],
            heading="Dream Bedroom Overview",
        ),
        FieldPanel("body"),
        InlinePanel("gallery_images", label="Room Gallery"),
        InlinePanel("shoppable_products", label="Shop This Room Products"),
    ]

    api_fields = [
        APIField("subtitle"),
        APIField("theme_tags"),
        APIField("client_story_label"),
        APIField("dimensions_sqm"),
        APIField("location"),
        APIField("cover_image", serializer=StructuredWagtailImageField()),
        APIField("body"),
        APIField("gallery_images"),
        APIField("shoppable_products"),
    ]


class RoomProjectGalleryImage(Orderable):
    page = ParentalKey(RoomProjectPage, on_delete=models.CASCADE, related_name="gallery_images")
    image = models.ForeignKey("wagtailimages.Image", on_delete=models.CASCADE, related_name="+")
    caption = models.CharField(max_length=240, blank=True)
    panels = [FieldPanel("image"), FieldPanel("caption")]
    api_fields = [
        APIField("image", serializer=StructuredWagtailImageField()),
        APIField("caption"),
    ]


class RoomShoppableProduct(Orderable):
    page = ParentalKey(
        RoomProjectPage, on_delete=models.CASCADE, related_name="shoppable_products"
    )
    product = models.ForeignKey(
        "commerce.Product", on_delete=models.CASCADE, related_name="featured_in_rooms"
    )
    placement_note = models.CharField(max_length=160, blank=True)
    panels = [FieldPanel("product"), FieldPanel("placement_note")]
    api_fields = [APIField("product_id"), APIField("placement_note")]


class PlayhousePage(Page):
    parent_page_types = ["portfolio.PortfolioIndexPage", "portfolio.HomePage"]

    subtitle = models.CharField(max_length=240, blank=True)
    architectural_style = models.CharField(max_length=120, default="French Garden Dollhouse")
    weatherproofing_spec = models.CharField(
        max_length=240,
        default="Kiln-dried treated timber, UV-resistant exterior enamel & insulated roofing",
    )
    cover_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    size_packages = StreamField(
        [("package", PlayhouseSizePackageBlock())], blank=True, use_json_field=True
    )
    body = StreamField(EditorialSectionBlock(), blank=True, use_json_field=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("subtitle"),
                FieldPanel("architectural_style"),
                FieldPanel("weatherproofing_spec"),
                FieldPanel("cover_image"),
            ],
            heading="Playhouse Specifications",
        ),
        FieldPanel("size_packages"),
        FieldPanel("body"),
        InlinePanel("gallery_images", label="Playhouse Gallery"),
    ]

    api_fields = [
        APIField("subtitle"),
        APIField("architectural_style"),
        APIField("weatherproofing_spec"),
        APIField("cover_image", serializer=StructuredWagtailImageField()),
        APIField("size_packages"),
        APIField("body"),
        APIField("gallery_images"),
    ]


class PlayhouseGalleryImage(Orderable):
    page = ParentalKey(PlayhousePage, on_delete=models.CASCADE, related_name="gallery_images")
    image = models.ForeignKey("wagtailimages.Image", on_delete=models.CASCADE, related_name="+")
    caption = models.CharField(max_length=240, blank=True)
    panels = [FieldPanel("image"), FieldPanel("caption")]
    api_fields = [
        APIField("image", serializer=StructuredWagtailImageField()),
        APIField("caption"),
    ]


class CommercialCaseStudyPage(Page):
    parent_page_types = ["portfolio.PortfolioIndexPage", "portfolio.HomePage"]

    client_name = models.CharField(max_length=160)
    location = models.CharField(max_length=200)
    venue_category = models.CharField(max_length=120, default="Experiential Retail & Kids Salon")
    area_sqm = models.DecimalField(max_digits=7, decimal_places=1, null=True, blank=True)
    completion_year = models.PositiveIntegerField(default=2025)
    scope_summary = models.CharField(
        max_length=255,
        default="Concept Direction, 3D Architecture, Bespoke Millwork & Turnkey Execution",
    )
    cover_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    body = StreamField(EditorialSectionBlock(), blank=True, use_json_field=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("client_name"),
                FieldPanel("location"),
                FieldPanel("venue_category"),
                FieldPanel("area_sqm"),
                FieldPanel("completion_year"),
                FieldPanel("scope_summary"),
                FieldPanel("cover_image"),
            ],
            heading="Commercial Case Study Metadata",
        ),
        FieldPanel("body"),
        InlinePanel("gallery_images", label="Venue Gallery"),
    ]

    api_fields = [
        APIField("client_name"),
        APIField("location"),
        APIField("venue_category"),
        APIField("area_sqm"),
        APIField("completion_year"),
        APIField("scope_summary"),
        APIField("cover_image", serializer=StructuredWagtailImageField()),
        APIField("body"),
        APIField("gallery_images"),
    ]


class CommercialGalleryImage(Orderable):
    page = ParentalKey(
        CommercialCaseStudyPage, on_delete=models.CASCADE, related_name="gallery_images"
    )
    image = models.ForeignKey("wagtailimages.Image", on_delete=models.CASCADE, related_name="+")
    caption = models.CharField(max_length=240, blank=True)
    panels = [FieldPanel("image"), FieldPanel("caption")]
    api_fields = [
        APIField("image", serializer=StructuredWagtailImageField()),
        APIField("caption"),
    ]
