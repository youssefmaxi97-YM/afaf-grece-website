import io
import uuid
from decimal import Decimal
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand
from django.db import transaction
from PIL import Image as PILImage, ImageDraw
from wagtail.images import get_image_model
from wagtail.models import Locale, Page, Site

from commerce.models import Category, Product, ProductGalleryImage, ProductVariant
from portfolio.models import (
    CommercialCaseStudyPage,
    CommercialGalleryImage,
    HomePage,
    PlayhouseGalleryImage,
    PlayhousePage,
    PortfolioIndexPage,
    RoomProjectGalleryImage,
    RoomProjectPage,
    RoomShoppableProduct,
)

SEED_IMAGES_DIR = Path(__file__).resolve().parent.parent.parent / "seed_images"


def _load_or_generate_image_bytes(filename: str, fallback_color: tuple[int, int, int]) -> bytes:
    candidate = SEED_IMAGES_DIR / filename
    if candidate.exists():
        return candidate.read_bytes()
    img = PILImage.new("RGB", (1280, 960), color=fallback_color)
    draw = ImageDraw.Draw(img)
    draw.rectangle([60, 60, 1220, 900], outline=(216, 167, 167), width=4)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


class Command(BaseCommand):
    help = "Idempotently seed Afaf Grece bilingual (EN/AR) portfolio pages, bespoke furniture catalog, and studio imagery."

    @transaction.atomic
    def handle(self, *args, **options):
        en_locale, _ = Locale.objects.get_or_create(language_code="en")
        ar_locale, _ = Locale.objects.get_or_create(language_code="ar")

        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="afaf.grece@gmail.com",
                password="afaf-studio-admin-2026",
            )

        ImageModel = get_image_model()

        def get_seed_image(title: str, filename: str, rgb=(243, 234, 228)):
            existing = ImageModel.objects.filter(title=title).first()
            if existing:
                return existing
            raw = _load_or_generate_image_bytes(filename, rgb)
            image_file = ImageFile(io.BytesIO(raw), name=filename)
            img = ImageModel(title=title, file=image_file)
            img.save()
            return img

        img_barbie_cover = get_seed_image(
            "Barbie Dream Bedroom Suite — New Cairo", "barbie_dream_bedroom_cover.jpg"
        )
        img_playhouse_cover = get_seed_image(
            "Laila's French Garden Playhouse", "playhouse_cover.jpg"
        )
        img_candyland_cover = get_seed_image(
            "Candy Land Flagship Venue — Trivium Mall", "candy_land_commercial_cover.jpg"
        )
        img_carriage_bed = get_seed_image(
            "Cinderella Bespoke Carriage Bed", "cinderella_carriage_bed.jpg"
        )
        img_scalloped_vanity = get_seed_image(
            "Barbie Scalloped Velvet Vanity Set", "barbie_scalloped_vanity.jpg"
        )
        img_cloud_chair = get_seed_image(
            "Candy Cloud Bouclé Armchair", "candy_cloud_armchair.jpg"
        )
        img_playhouse_real_1 = get_seed_image(
            "Afaf Grece Garden Dollhouse — Evening Illumination", "playhouse_real_1.jpg"
        )
        img_playhouse_real_2 = get_seed_image(
            "Afaf Grece Garden Dollhouse — Bespoke Interior Detail", "playhouse_real_2.jpg"
        )
        img_candyland_real_1 = get_seed_image(
            "Candy Land Trivium — Experiential Confections Hall", "candyland_real_1.jpg"
        )
        img_candyland_real_2 = get_seed_image(
            "Candy Land Trivium — Custom Architectural Millwork", "candyland_real_2.jpg"
        )

        # --- 1. Categories (EN & AR) ---
        cat_specs = [
            {
                "key": uuid.UUID("11111111-1111-1111-1111-111111111101"),
                "slug": "statement-beds",
                "room_scope": Category.RoomScope.BEDROOM,
                "en_name": "Statement Beds",
                "ar_name": "أسرّة فاخرة مُصممة خصيصاً",
                "en_desc": "Hand-sculpted beechwood and couture velvet beds tailored to your child's room.",
                "ar_desc": "أسرّة منحوتة يدوياً من خشب الزان الطبيعي والمخمل الفاخر لغرف نوم الأحلام.",
                "img": img_carriage_bed,
            },
            {
                "key": uuid.UUID("11111111-1111-1111-1111-111111111102"),
                "slug": "vanities-dressing",
                "room_scope": Category.RoomScope.BEDROOM,
                "en_name": "Vanities & Dressing",
                "ar_name": "وحدات تسريحة ومرايا مضيئة",
                "en_desc": "Illuminated brass-trimmed vanities and tufted seating for dream bedrooms.",
                "ar_desc": "تسريحات مخملية مع مرايا مقوسة مضيئة وتفاصيل نحاسية دافئة.",
                "img": img_scalloped_vanity,
            },
            {
                "key": uuid.UUID("11111111-1111-1111-1111-111111111103"),
                "slug": "playhouse-editions",
                "room_scope": Category.RoomScope.PLAYHOUSE,
                "en_name": "Playhouse Furniture",
                "ar_name": "أثاث بيوت الحدائق",
                "en_desc": "Scaled timber reading nooks, tea tables, and cushions crafted for garden playhouses.",
                "ar_desc": "أركان قراءة ومقاعد خشبية مصممة خصيصاً لبيوت الألعاب في الحدائق.",
                "img": img_playhouse_cover,
            },
            {
                "key": uuid.UUID("11111111-1111-1111-1111-111111111104"),
                "slug": "lounge-accents",
                "room_scope": Category.RoomScope.DECOR,
                "en_name": "Lounge & Seating",
                "ar_name": "مقاعد وإكسسوارات",
                "en_desc": "Soft bouclé armchairs, ottomans, and tactile accents ready to ship across Egypt.",
                "ar_desc": "كراسي بوكليه ناعمة وقطع ديكور جاهزة للشحن الفوري داخل مصر.",
                "img": img_cloud_chair,
            },
        ]

        cats_en: dict[str, Category] = {}
        cats_ar: dict[str, Category] = {}
        for spec in cat_specs:
            c_en, _ = Category.objects.update_or_create(
                locale=en_locale,
                slug=spec["slug"],
                defaults={
                    "translation_key": spec["key"],
                    "name": spec["en_name"],
                    "room_scope": spec["room_scope"],
                    "description": spec["en_desc"],
                    "hero_image": spec["img"],
                },
            )
            c_ar, _ = Category.objects.update_or_create(
                locale=ar_locale,
                slug=spec["slug"],
                defaults={
                    "translation_key": spec["key"],
                    "name": spec["ar_name"],
                    "room_scope": spec["room_scope"],
                    "description": spec["ar_desc"],
                    "hero_image": spec["img"],
                },
            )
            cats_en[spec["slug"]] = c_en
            cats_ar[spec["slug"]] = c_ar

        # --- 2. Furniture Products & Variants (EN & AR) ---
        product_specs = [
            {
                "key": uuid.UUID("22222222-2222-2222-2222-222222222201"),
                "slug": "cinderella-carriage-bed",
                "cat_slug": "statement-beds",
                "is_made_to_order": True,
                "lead_time_weeks": 6,
                "dimensions": "L 238 × W 148 × H 198 cm (Mattress 120 × 200 cm)",
                "img": img_carriage_bed,
                "extra_imgs": [img_barbie_cover],
                "en": {
                    "name": "Cinderella Carriage Bed",
                    "tagline": "Hand-carved solid beechwood fairy-tale carriage bed with custom name crest.",
                    "desc": (
                        "Sculpted in our New Cairo atelier from kiln-dried solid European beechwood, "
                        "upholstered in stain-resistant Italian cotton velvet with warm champagne-gold leaf moldings "
                        "and concealed warm LED canopy reading lights. Includes an optional custom-engraved brass & velvet "
                        "crest personalized with your child's name."
                    ),
                    "care": "Brush velvet gently with a soft upholstery brush; wipe gilded woodwork with a dry microfiber cloth.",
                    "variants": [
                        {
                            "sku": "AG-CCB-BLUSH",
                            "color": "Couture Blush",
                            "color_hex": "#E8C5C5",
                            "material_fabric": "Italian Velvet & Champagne Beechwood",
                            "size": "Twin Couture (120×200 cm)",
                            "price_egp": Decimal("98000.00"),
                            "stock_qty": 2,
                            "allow_custom_name": True,
                        },
                        {
                            "sku": "AG-CCB-PEARL",
                            "color": "Pearl Ivory",
                            "color_hex": "#F3EAE4",
                            "material_fabric": "Bouclé Velvet & Brushed Rose Gold",
                            "size": "Full Royal (140×200 cm)",
                            "price_egp": Decimal("108000.00"),
                            "stock_qty": 1,
                            "allow_custom_name": True,
                        },
                    ],
                },
                "ar": {
                    "name": "سرير عربة سندريلا الملكي",
                    "tagline": "سرير منحوت يدوياً من خشب الزان الطبيعي والمخمل الإيطالي مع إمكانية حفر اسم طفلتك.",
                    "desc": (
                        "قطعة فنية مُنفذة في أتيليه عفاف جريس بالقاهرة الجديدة من خشب الزان الأوروبي المجفف، "
                        "مع تنجيد مخملي ناعم مقاوم للبقع وتفاصيل ذهبية دافئة وإضاءة داخلية هادئة للقراءة، "
                        "مع لوحة مخصصة تحمل اسم طفلتك."
                    ),
                    "care": "يُنظف المخمل بفرشاة ناعمة جافة وتُمسح التفاصيل الخشبية بقطعة قماش مايكروفايبر.",
                    "variants": [
                        {
                            "sku": "AG-CCB-BLUSH-AR",
                            "color": "وردي بودري فاخر",
                            "color_hex": "#E8C5C5",
                            "material_fabric": "مخمل إيطالي وخشب زان شامبين",
                            "size": "مقاس مفرد كبير (120×200 سم)",
                            "price_egp": Decimal("98000.00"),
                            "stock_qty": 2,
                            "allow_custom_name": True,
                        },
                        {
                            "sku": "AG-CCB-PEARL-AR",
                            "color": "عاجي لؤلؤي",
                            "color_hex": "#F3EAE4",
                            "material_fabric": "مخمل لؤلؤي وتفاصيل روز جولد",
                            "size": "مقاس ملكي (140×200 سم)",
                            "price_egp": Decimal("108000.00"),
                            "stock_qty": 1,
                            "allow_custom_name": True,
                        },
                    ],
                },
            },
            {
                "key": uuid.UUID("22222222-2222-2222-2222-222222222202"),
                "slug": "barbie-scalloped-vanity",
                "cat_slug": "vanities-dressing",
                "is_made_to_order": False,
                "lead_time_weeks": 1,
                "dimensions": "W 115 × D 52 × H 155 cm (Includes Tufted Ottoman)",
                "img": img_scalloped_vanity,
                "extra_imgs": [img_barbie_cover],
                "en": {
                    "name": "Barbie Scalloped Vanity & Arch Mirror",
                    "tagline": "Upholstered scalloped dressing table with warm halo-lit brass mirror and tufted pouf.",
                    "desc": (
                        "Designed originally for our signature Barbie Dream Bedroom in New Cairo, this scalloped silhouette "
                        "features soft-close maple drawers, brushed brass legs, a warm 3000K dimmable arched mirror, "
                        "and a matching deep-tufted velvet pouf."
                    ),
                    "care": "Spot clean velvet with neutral pH upholstery cleaner; clean mirror with ammonia-free glass spray.",
                    "variants": [
                        {
                            "sku": "AG-BSV-ROSE",
                            "color": "Dusty Rose",
                            "color_hex": "#D8A7A7",
                            "material_fabric": "Stain-Guard Velvet & Brushed Brass",
                            "size": "Standard Vanity Set",
                            "price_egp": Decimal("44500.00"),
                            "stock_qty": 4,
                            "allow_custom_name": True,
                        },
                        {
                            "sku": "AG-BSV-CREAM",
                            "color": "Warm Cream",
                            "color_hex": "#F3EAE4",
                            "material_fabric": "Linen Velvet & Satin Brass",
                            "size": "Standard Vanity Set",
                            "price_egp": Decimal("44500.00"),
                            "stock_qty": 3,
                            "allow_custom_name": False,
                        },
                    ],
                },
                "ar": {
                    "name": "تسريحة باربي الصدفية مع مرآة مقوسة مضيئة",
                    "tagline": "تسريحة مخملية بتصميم مموج مع مرآة نحاسية مضيئة وبوف مبطن متناسق.",
                    "desc": (
                        "صُممت خصيصاً ضمن جناح غرفة أحلام باربي في القاهرة الجديدة، وتجمع بين أدراج خشبية هادئة الإغلاق، "
                        "أرجل نحاسية مصقولة، وإضاءة دافئة مدمجة في المرآة المقوسة."
                    ),
                    "care": "تُنظف البقع الخفيفة بمنظف مفروشات متعادل وتُمسح المرآة بمنظف خالٍ من الأمونيا.",
                    "variants": [
                        {
                            "sku": "AG-BSV-ROSE-AR",
                            "color": "وردي مغبر",
                            "color_hex": "#D8A7A7",
                            "material_fabric": "مخمل مقاوم للبقع ونحاس مصقول",
                            "size": "طقم تسريحة قياسي",
                            "price_egp": Decimal("44500.00"),
                            "stock_qty": 4,
                            "allow_custom_name": True,
                        },
                        {
                            "sku": "AG-BSV-CREAM-AR",
                            "color": "كريمي دافئ",
                            "color_hex": "#F3EAE4",
                            "material_fabric": "مخمل كتاني ونحاس ساتان",
                            "size": "طقم تسريحة قياسي",
                            "price_egp": Decimal("44500.00"),
                            "stock_qty": 3,
                            "allow_custom_name": False,
                        },
                    ],
                },
            },
            {
                "key": uuid.UUID("22222222-2222-2222-2222-222222222203"),
                "slug": "candy-cloud-armchair",
                "cat_slug": "lounge-accents",
                "is_made_to_order": False,
                "lead_time_weeks": 1,
                "dimensions": "W 78 × D 74 × H 68 cm",
                "img": img_cloud_chair,
                "extra_imgs": [],
                "en": {
                    "name": "Candy Cloud Bouclé Armchair",
                    "tagline": "Sculptural cloud-back children's armchair in tactile ivory bouclé and dusty rose linen.",
                    "desc": (
                        "A serene Nordic-editorial accent seat scaled for children's reading corners and bedrooms. "
                        "Built over a solid oak frame with turned timber legs and a reversible dusty-rose lumbar pillow."
                    ),
                    "care": "Removable cushion covers; dry-clean recommended.",
                    "variants": [
                        {
                            "sku": "AG-CCA-IVORY",
                            "color": "Ivory & Blush",
                            "color_hex": "#F3EAE4",
                            "material_fabric": "Belgian Bouclé & Solid Oak",
                            "size": "Junior Lounge",
                            "price_egp": Decimal("22800.00"),
                            "stock_qty": 6,
                            "allow_custom_name": False,
                        }
                    ],
                },
                "ar": {
                    "name": "كرسي كاندي كلاود البوكليه",
                    "tagline": "كرسي قراءة منحوت من قماش البوكليه العاجي مع وسادة وردية ناعمة وأرجل بلوط طبيعي.",
                    "desc": (
                        "قطعة هادئة مستوحاة من التصميم الإسكندنافي الراقي لأركان القراءة وغرف الأطفال، "
                        "بهيكل متين من خشب البلوط الطبيعي ووسائد مريحة قابلة للفك."
                    ),
                    "care": "أغطية الوسائد قابلة للإزالة؛ يُنصح بالتنظيف الجاف.",
                    "variants": [
                        {
                            "sku": "AG-CCA-IVORY-AR",
                            "color": "عاجي مع وردي هادئ",
                            "color_hex": "#F3EAE4",
                            "material_fabric": "بوكليه بلجيكي وخشب بلوط",
                            "size": "مقاس جونيور",
                            "price_egp": Decimal("22800.00"),
                            "stock_qty": 6,
                            "allow_custom_name": False,
                        }
                    ],
                },
            },
            {
                "key": uuid.UUID("22222222-2222-2222-2222-222222222204"),
                "slug": "petite-playhouse-reading-nook",
                "cat_slug": "playhouse-editions",
                "is_made_to_order": True,
                "lead_time_weeks": 4,
                "dimensions": "W 130 × D 55 × H 145 cm",
                "img": img_playhouse_cover,
                "extra_imgs": [img_playhouse_real_1],
                "en": {
                    "name": "Maisonette Playhouse Reading Bench",
                    "tagline": "Built-in style wooden storage bench, book display, and outdoor-grade cushions.",
                    "desc": (
                        "Crafted to fit inside our Garden Playhouses or bedroom alcoves, combining hidden toy drawers, "
                        "scalloped book ledges, and Sunbrella weather-resistant cushions with custom name embroidery."
                    ),
                    "care": "Wipe timber with damp cloth; cushion covers are machine-washable at 30°C.",
                    "variants": [
                        {
                            "sku": "AG-PRN-TERRACOTTA",
                            "color": "Terracotta Rose",
                            "color_hex": "#9E6B6B",
                            "material_fabric": "Finnish Pine & Sunbrella Linen",
                            "size": "130 cm Alcove Bench",
                            "price_egp": Decimal("36000.00"),
                            "stock_qty": 2,
                            "allow_custom_name": True,
                        }
                    ],
                },
                "ar": {
                    "name": "ركن القراءة الخشبي لبيوت الحدائق",
                    "tagline": "مقعد قراءة خشبي مع وحدة تخزين ألعاب ووسائد خارجية مطرزة بالاسم.",
                    "desc": (
                        "مُصمم ليناسب بيوت الحدائق أو غرف النوم، يضم أدراج تخزين مخفية ورفوف كتب مموجة "
                        "مع وسائد مقاومة للعوامل الجوية وإمكانية تطريز اسم الطفل."
                    ),
                    "care": "يُمسح الخشب بقطعة مبللة خفيفة؛ أغطية الوسائد قابلة للغسل بدرجة 30 مئوية.",
                    "variants": [
                        {
                            "sku": "AG-PRN-TERRACOTTA-AR",
                            "color": "تيراكوتا روز",
                            "color_hex": "#9E6B6B",
                            "material_fabric": "خشب صنوبر فنلندي وكتان خارجي",
                            "size": "مقعد 130 سم",
                            "price_egp": Decimal("36000.00"),
                            "stock_qty": 2,
                            "allow_custom_name": True,
                        }
                    ],
                },
            },
        ]

        products_en: dict[str, Product] = {}
        products_ar: dict[str, Product] = {}

        for p_spec in product_specs:
            for lang_code, loc, cat_map, target_map in (
                ("en", en_locale, cats_en, products_en),
                ("ar", ar_locale, cats_ar, products_ar),
            ):
                localized = p_spec[lang_code]
                prod, _ = Product.objects.update_or_create(
                    locale=loc,
                    slug=p_spec["slug"],
                    defaults={
                        "translation_key": p_spec["key"],
                        "category": cat_map[p_spec["cat_slug"]],
                        "name": localized["name"],
                        "short_tagline": localized["tagline"],
                        "base_description": localized["desc"],
                        "dimensions": p_spec["dimensions"],
                        "care_guide": localized["care"],
                        "lead_time_weeks": p_spec["lead_time_weeks"],
                        "is_made_to_order": p_spec["is_made_to_order"],
                        "featured_image": p_spec["img"],
                    },
                )
                prod.gallery_images.all().delete()
                ProductGalleryImage.objects.create(
                    product=prod, sort_order=0, image=p_spec["img"], alt_text=localized["name"]
                )
                for g_idx, extra_img in enumerate(p_spec["extra_imgs"], start=1):
                    ProductGalleryImage.objects.create(
                        product=prod, sort_order=g_idx, image=extra_img, alt_text=localized["name"]
                    )

                for v_idx, v_data in enumerate(localized["variants"]):
                    ProductVariant.objects.update_or_create(
                        sku=v_data["sku"],
                        defaults={
                            "product": prod,
                            "sort_order": v_idx,
                            "color": v_data["color"],
                            "color_hex": v_data["color_hex"],
                            "material_fabric": v_data["material_fabric"],
                            "size": v_data["size"],
                            "price_egp": v_data["price_egp"],
                            "stock_qty": v_data["stock_qty"],
                            "allow_custom_name": v_data["allow_custom_name"],
                        },
                    )
                target_map[p_spec["slug"]] = prod

        # --- 3. Wagtail Page Trees (EN & AR) ---
        root_page = Page.get_first_root_node()

        # Remove stock Wagtail welcome page if present
        for welcome in Page.objects.child_of(root_page).exclude(
            content_type__model="homepage"
        ):
            welcome.delete()
        root_page.refresh_from_db()

        home_key = uuid.UUID("33333333-3333-3333-3333-333333333301")
        portfolio_key = uuid.UUID("33333333-3333-3333-3333-333333333302")
        room_key = uuid.UUID("33333333-3333-3333-3333-333333333303")
        playhouse_key = uuid.UUID("33333333-3333-3333-3333-333333333304")
        commercial_key = uuid.UUID("33333333-3333-3333-3333-333333333305")

        def upsert_child_page(parent: Page, model_cls, lookup_kwargs: dict, defaults: dict):
            parent.refresh_from_db()
            instance = model_cls.objects.filter(**lookup_kwargs).first()
            if instance:
                for k, v in defaults.items():
                    setattr(instance, k, v)
                instance.save_revision().publish()
                return instance
            instance = model_cls(**lookup_kwargs, **defaults)
            parent.add_child(instance=instance)
            instance.save_revision().publish()
            return instance

        home_en = upsert_child_page(
            root_page,
            HomePage,
            {"locale": en_locale, "slug": "home"},
            {
                "translation_key": home_key,
                "title": "Afaf Grece — Interior Architecture & Bespoke Worlds",
                "hero_tagline": "From Concept to Reality — Dream Spaces & Bespoke Furniture",
                "primary_cta_label": "Explore Projects",
                "secondary_cta_label": "Shop Furniture",
                "studio_location_badge": "Mivida Compound, Boulevard, Fifth Settlement, New Cairo",
                "trust_strip": [
                    ("metric", {"value": "Mivida Studio", "label": "Boulevard, Fifth Settlement · New Cairo"}),
                    ("metric", {"value": "242K+", "label": "Design Community Following"}),
                    ("metric", {"value": "90% Recommended", "label": "Verified Across 355+ Client Reviews"}),
                    ("metric", {"value": "Turnkey Atelier", "label": "3D Architecture, Millwork & Installation"}),
                ],
                "featured_collections": [
                    (
                        "collection",
                        {
                            "title": "Dream Bedrooms",
                            "subtitle": "Tailored suites designed around each child's story",
                            "category_slug": "statement-beds",
                            "image": img_barbie_cover,
                            "link_url": "/en/projects/rooms/barbie-dream-bedroom",
                        },
                    ),
                    (
                        "collection",
                        {
                            "title": "Garden Playhouses",
                            "subtitle": "Weatherproof architectural dollhouses in S / M / L editions",
                            "category_slug": "playhouse-editions",
                            "image": img_playhouse_cover,
                            "link_url": "/en/projects/playhouses/lailas-garden-playhouse",
                        },
                    ),
                    (
                        "collection",
                        {
                            "title": "Commercial Spaces",
                            "subtitle": "Experiential retail, candy boutiques & kids salons",
                            "category_slug": "lounge-accents",
                            "image": img_candyland_cover,
                            "link_url": "/en/projects/commercial/candy-land-commercial-venue",
                        },
                    ),
                ],
                "shoppable_lookbooks": [
                    (
                        "lookbook",
                        {
                            "room_title": "Laila's Barbie Suite — Shop This Room",
                            "caption": "Every bespoke piece in our New Cairo bedroom projects can be ordered individually or tailored to your dimensions.",
                            "room_image": img_barbie_cover,
                            "project_url": "/en/projects/rooms/barbie-dream-bedroom",
                            "hotspots": [
                                {
                                    "product_slug": "cinderella-carriage-bed",
                                    "label": "Cinderella Carriage Bed",
                                    "price_egp": Decimal("98000.00"),
                                    "x_percent": 54,
                                    "y_percent": 62,
                                },
                                {
                                    "product_slug": "barbie-scalloped-vanity",
                                    "label": "Barbie Scalloped Vanity Set",
                                    "price_egp": Decimal("44500.00"),
                                    "x_percent": 84,
                                    "y_percent": 66,
                                },
                            ],
                        },
                    )
                ],
            },
        )

        Site.objects.update_or_create(
            is_default_site=True,
            defaults={
                "hostname": "localhost",
                "port": 8000,
                "site_name": "Afaf Grece",
                "root_page": home_en,
            },
        )

        home_ar = upsert_child_page(
            root_page,
            HomePage,
            {"locale": ar_locale, "slug": "home-ar"},
            {
                "translation_key": home_key,
                "title": "عفاف جريس — العمارة الداخلية وأثاث الأحلام",
                "hero_tagline": "من الفكرة إلى الواقع — مساحات أحلام وأثاث مُصمم خصيصاً",
                "primary_cta_label": "استكشف المشاريع",
                "secondary_cta_label": "تسوق الأثاث",
                "studio_location_badge": "كمباوند ميفيدا، البوليفارد، التجمع الخامس، القاهرة الجديدة",
                "trust_strip": [
                    ("metric", {"value": "استوديو ميفيدا", "label": "منطقة البوليفارد · التجمع الخامس"}),
                    ("metric", {"value": "+242 ألف", "label": "مجتمع متابعين لعشاق التصميم"}),
                    ("metric", {"value": "90% توصية العملاء", "label": "أكثر من 355 تقييم موثق"}),
                    ("metric", {"value": "تنفيذ متكامل", "label": "من الفكرة والتصميم ثلاثي الأبعاد حتى التسليم"}),
                ],
                "featured_collections": [
                    (
                        "collection",
                        {
                            "title": "غرف نوم الأحلام",
                            "subtitle": "أجنحة مصممة ومُنفذة بالكامل على مقاس خيال طفلك",
                            "category_slug": "statement-beds",
                            "image": img_barbie_cover,
                            "link_url": "/ar/projects/rooms/barbie-dream-bedroom",
                        },
                    ),
                    (
                        "collection",
                        {
                            "title": "بيوت الألعاب للحدائق",
                            "subtitle": "بيوت خشبية معمارية مقاومة للعوامل الجوية بمقاسات S / M / L",
                            "category_slug": "playhouse-editions",
                            "image": img_playhouse_cover,
                            "link_url": "/ar/projects/playhouses/lailas-garden-playhouse",
                        },
                    ),
                    (
                        "collection",
                        {
                            "title": "المساحات التجارية",
                            "subtitle": "تصميم وتنفيذ متاجر الحلويات وصالونات الأطفال الترفيهية",
                            "category_slug": "lounge-accents",
                            "image": img_candyland_cover,
                            "link_url": "/ar/projects/commercial/candy-land-commercial-venue",
                        },
                    ),
                ],
                "shoppable_lookbooks": [
                    (
                        "lookbook",
                        {
                            "room_title": "غرفة أحلام ليلى — تسوق قطع الغرفة",
                            "caption": "يمكنك طلب كل قطعة أثاث مصممة في مشاريعنا بشكل منفرد أو تخصيصها بمقاسات وألوان مساحتك.",
                            "room_image": img_barbie_cover,
                            "project_url": "/ar/projects/rooms/barbie-dream-bedroom",
                            "hotspots": [
                                {
                                    "product_slug": "cinderella-carriage-bed",
                                    "label": "سرير عربة سندريلا الملكي",
                                    "price_egp": Decimal("98000.00"),
                                    "x_percent": 54,
                                    "y_percent": 62,
                                },
                                {
                                    "product_slug": "barbie-scalloped-vanity",
                                    "label": "تسريحة باربي الصدفية المضيئة",
                                    "price_egp": Decimal("44500.00"),
                                    "x_percent": 84,
                                    "y_percent": 66,
                                },
                            ],
                        },
                    )
                ],
            },
        )

        portfolio_en = upsert_child_page(
            home_en,
            PortfolioIndexPage,
            {"locale": en_locale, "slug": "projects"},
            {
                "translation_key": portfolio_key,
                "title": "Architectural Portfolio",
                "intro": "<p>From bespoke children's suites and garden dollhouses to Egypt's most imaginative commercial destinations.</p>",
            },
        )
        portfolio_ar = upsert_child_page(
            home_ar,
            PortfolioIndexPage,
            {"locale": ar_locale, "slug": "projects"},
            {
                "translation_key": portfolio_key,
                "title": "أعمالنا ومشاريعنا",
                "intro": "<p>من غرف نوم الأحلام وبيوت الحدائق إلى أكبر الوجهات التجارية الترفيهية في مصر.</p>",
            },
        )

        # --- Barbie Dream Bedroom (EN & AR) ---
        room_en = upsert_child_page(
            portfolio_en,
            RoomProjectPage,
            {"locale": en_locale, "slug": "barbie-dream-bedroom"},
            {
                "translation_key": room_key,
                "title": "Barbie Dream Bedroom",
                "subtitle": "A surprise birthday suite crafted from scratch for Laila in Fifth Settlement — pairing Parisian architectural moldings with soft blush velvet millwork.",
                "theme_tags": ["Barbie Couture", "Birthday Suite", "Bespoke Millwork", "Fifth Settlement"],
                "client_story_label": "Commissioned as a surprise birthday gift for Laila",
                "dimensions_sqm": Decimal("28.5"),
                "location": "Fifth Settlement, New Cairo",
                "cover_image": img_barbie_cover,
                "body": [
                    (
                        "rich_paragraph",
                        "<p>Commissioned as an unforgettable birthday surprise for Laila, this 28.5 sqm bedroom balances joyful Barbie romance with enduring architectural calm. Rather than overwhelming walls with saturated pigment, our studio framed the suite in warm ivory paneling, fluted wardrobes with concealed 2700K cove lighting, and chevron oak flooring.</p>",
                    ),
                    (
                        "pull_quote",
                        {
                            "quote": "When dad commissions a surprise bedroom for Laila — and mom's reaction is even bigger than her daughter's.",
                            "attribution": "Afaf Grece Studio Journal",
                        },
                    ),
                    (
                        "full_bleed_image",
                        {
                            "image": img_scalloped_vanity,
                            "caption": "Custom scalloped velvet dressing table with halo-illuminated brass arch mirror.",
                        },
                    ),
                ],
            },
        )
        room_en.gallery_images.all().delete()
        for idx, (g_img, cap) in enumerate(
            [
                (img_barbie_cover, "Full suite elevation with fluted wardrobes, canopy headboard, and arched vanity niche."),
                (img_scalloped_vanity, "Bespoke Barbie scalloped velvet vanity and tufted brass-ring pouf."),
                (img_carriage_bed, "Optional fairy-tale carriage bed edition crafted in solid beechwood."),
                (img_cloud_chair, "Reading corner styled with the Candy Cloud bouclé lounge chair."),
            ]
        ):
            RoomProjectGalleryImage.objects.create(page=room_en, sort_order=idx, image=g_img, caption=cap)

        room_en.shoppable_products.all().delete()
        RoomShoppableProduct.objects.create(
            page=room_en,
            sort_order=0,
            product=products_en["barbie-scalloped-vanity"],
            placement_note="Featured in the illuminated arched dressing alcove",
        )
        RoomShoppableProduct.objects.create(
            page=room_en,
            sort_order=1,
            product=products_en["cinderella-carriage-bed"],
            placement_note="Available as a bespoke centerpiece bed upgrade with custom name crest",
        )
        RoomShoppableProduct.objects.create(
            page=room_en,
            sort_order=2,
            product=products_en["candy-cloud-armchair"],
            placement_note="Window reading corner accent chair",
        )

        room_ar = upsert_child_page(
            portfolio_ar,
            RoomProjectPage,
            {"locale": ar_locale, "slug": "barbie-dream-bedroom"},
            {
                "translation_key": room_key,
                "title": "غرفة أحلام باربي — جناح ليلى",
                "subtitle": "هدية عيد ميلاد مفاجئة صُممت ونُفذت بالكامل في التجمع الخامس — تجمع بين البانوهات الكلاسيكية الهادئة والنجارة المخملية المخصصة.",
                "theme_tags": ["باربي كوتور", "هدية عيد ميلاد", "نجارة مخصصة", "التجمع الخامس"],
                "client_story_label": "مفاجأة عيد ميلاد مصممة خصيصاً للطفلة ليلى",
                "dimensions_sqm": Decimal("28.5"),
                "location": "التجمع الخامس، القاهرة الجديدة",
                "cover_image": img_barbie_cover,
                "body": [
                    (
                        "rich_paragraph",
                        "<p>صُممت هذه الغرفة بمساحة 28.5 متر مربع كهدية عيد ميلاد استثنائية لليلى، حيث حرص استوديو عفاف جريس على المزج بين عالم باربي الحالم والهدوء المعماري الراقي عبر حوائط كريمية دافئة، خزائن مضلعة بإضاءة مخفية، وأرضيات باركيه بلوط طبيعي.</p>",
                    ),
                    (
                        "pull_quote",
                        {
                            "quote": "لما بابا يقرر يجيب أوضة هدية لليلى وريأكشن مامت ليلى يبقى أعلى من بنتها — أجمل لحظة بنعيشها عند التسليم.",
                            "attribution": "مذكرات استوديو عفاف جريس",
                        },
                    ),
                ],
            },
        )
        room_ar.gallery_images.all().delete()
        for idx, (g_img, cap) in enumerate(
            [
                (img_barbie_cover, "لقطة كاملة للجناح توضح الخزائن المضلعة والسرير المبطن وركن التسريحة المقوس."),
                (img_scalloped_vanity, "تسريحة باربي الصدفية المصنوعة من المخمل المقاوم للبقع مع مرآة نحاسية مضيئة."),
                (img_carriage_bed, "سرير عربة سندريلا الملكي المتاح بالطلب مع حفر الاسم."),
                (img_cloud_chair, "ركن القراءة الهادئ مع كرسي كاندي كلاود البوكليه."),
            ]
        ):
            RoomProjectGalleryImage.objects.create(page=room_ar, sort_order=idx, image=g_img, caption=cap)

        room_ar.shoppable_products.all().delete()
        RoomShoppableProduct.objects.create(
            page=room_ar,
            sort_order=0,
            product=products_ar["barbie-scalloped-vanity"],
            placement_note="القطعة الرئيسية في ركن التسريحة المقوس المضيء",
        )
        RoomShoppableProduct.objects.create(
            page=room_ar,
            sort_order=1,
            product=products_ar["cinderella-carriage-bed"],
            placement_note="متاح كسرير رئيسي مُصمم بالطلب مع لوحة باسم الطفلة",
        )
        RoomShoppableProduct.objects.create(
            page=room_ar,
            sort_order=2,
            product=products_ar["candy-cloud-armchair"],
            placement_note="كرسي ركن القراءة بجوار النافذة",
        )

        # --- Laila's Garden Playhouse (EN & AR) ---
        playhouse_en = upsert_child_page(
            portfolio_en,
            PlayhousePage,
            {"locale": en_locale, "slug": "lailas-garden-playhouse"},
            {
                "translation_key": playhouse_key,
                "title": "Laila's Garden Playhouse",
                "subtitle": "A storybook French dollhouse moment in the garden — engineered with weatherproof timber, brass porch lanterns, and custom interior millwork.",
                "architectural_style": "French Courtyard Dollhouse",
                "weatherproofing_spec": "Marine-sealed Finnish pine, UV exterior enamel, insulated shingle roof & low-voltage warm LED lighting",
                "cover_image": img_playhouse_cover,
                "size_packages": [
                    (
                        "package",
                        {
                            "size_code": "S",
                            "name": "Petite Maison (S)",
                            "dimensions": "2.2m × 2.0m · Height 2.4m (4.4 sqm)",
                            "starting_price_egp": Decimal("145000.00"),
                            "lead_time_weeks": 5,
                            "highlights": [
                                "Covered porch with flower boxes & scalloped awning",
                                "Insulated walls, operable casement windows & Dutch door",
                                "Built-in reading bench & warm 12V LED lantern lighting",
                            ],
                        },
                    ),
                    (
                        "package",
                        {
                            "size_code": "M",
                            "name": "Signature Courtyard Villa (M)",
                            "dimensions": "3.0m × 2.6m · Height 2.75m (7.8 sqm)",
                            "starting_price_egp": Decimal("215000.00"),
                            "lead_time_weeks": 6,
                            "highlights": [
                                "Wrap-around picket veranda & custom child's name facade plaque",
                                "Bespoke play kitchen, reading alcove & concealed AC prep",
                                "Full garden delivery & turnkey installation by Afaf Grece crew",
                            ],
                        },
                    ),
                    (
                        "package",
                        {
                            "size_code": "L",
                            "name": "Grand Two-Story Pavilion (L)",
                            "dimensions": "3.8m × 3.2m · Height 3.3m with Mezzanine Loft (12.2 sqm)",
                            "starting_price_egp": Decimal("295000.00"),
                            "lead_time_weeks": 8,
                            "highlights": [
                                "Interior staircase to stargazing mezzanine loft & Juliet balcony",
                                "Split-AC concealed housing, acoustic insulation & custom wallpaper",
                                "Bespoke furniture suite included (reading bench, tea table & stools)",
                            ],
                        },
                    ),
                ],
                "body": [
                    (
                        "rich_paragraph",
                        "<p>Designed to sit effortlessly inside private villa gardens across Mivida, Katameya Dunes, and Sheikh Zayed, Laila's Garden Playhouse turns outdoor lawns into an heirloom architectural retreat. Every playhouse is pre-engineered in our workshop and assembled on-site with exterior-grade timber, insulated roofing, and concealed electrical conduits.</p>",
                    ),
                    (
                        "pull_quote",
                        {
                            "quote": "A little 'Dollhouse' moment in the garden — built like real architecture, scaled for childhood wonder.",
                            "attribution": "Afaf Grece",
                        },
                    ),
                ],
            },
        )
        playhouse_en.gallery_images.all().delete()
        for idx, (g_img, cap) in enumerate(
            [
                (img_playhouse_cover, "Daylight garden elevation with striped scalloped awning, brass lanterns, and reading bench."),
                (img_playhouse_real_1, "Completed evening garden installation showcasing custom picket veranda and warm interior glow."),
                (img_playhouse_real_2, "Hand-finished exterior millwork, scalloped trim, and custom porch seating."),
            ]
        ):
            PlayhouseGalleryImage.objects.create(page=playhouse_en, sort_order=idx, image=g_img, caption=cap)

        playhouse_ar = upsert_child_page(
            portfolio_ar,
            PlayhousePage,
            {"locale": ar_locale, "slug": "lailas-garden-playhouse"},
            {
                "translation_key": playhouse_key,
                "title": "بيت حديقة ليلى (Dollhouse)",
                "subtitle": "لحظة خيالية في قلب الحديقة — بيت ألعاب معماري منفذ من الأخشاب المعالجة المقاومة للعوامل الجوية مع شرفة مضيئة وأثاث داخلي مخصص.",
                "architectural_style": "بيت حديقة فرنسي كلاسيكي",
                "weatherproofing_spec": "خشب صنوبر فنلندي معالج، دهانات خارجية مقاومة للشمس، سقف معزول حرارياً وإضاءة LED آمنة",
                "cover_image": img_playhouse_cover,
                "size_packages": [
                    (
                        "package",
                        {
                            "size_code": "S",
                            "name": "باقة بيتيت ميزون (S)",
                            "dimensions": "2.2 م × 2.0 م · ارتفاع 2.4 م (4.4 م²)",
                            "starting_price_egp": Decimal("145000.00"),
                            "lead_time_weeks": 5,
                            "highlights": [
                                "شرفة أمامية مع أحواض زهور ومظلة قماشية مموجة",
                                "حوائط معزولة ونوافذ عملية وباب مقسوم كلاسيكي",
                                "مقعد قراءة مدمج وإضاءة فوانيس دافئة آمنة للأطفال",
                            ],
                        },
                    ),
                    (
                        "package",
                        {
                            "size_code": "M",
                            "name": "باقة فيلا الحديقة المميزة (M)",
                            "dimensions": "3.0 م × 2.6 م · ارتفاع 2.75 م (7.8 م²)",
                            "starting_price_egp": Decimal("215000.00"),
                            "lead_time_weeks": 6,
                            "highlights": [
                                "شرفة محيطة بسور خشبي ولوحة واجهة محفورة باسم الطفل",
                                "مطبخ ألعاب خشبي وركن قراءة مع تجهيز مخفي للتكييف",
                                "توريد وتركيب كامل في حديقة الفيلا بواسطة فريق عفاف جريس",
                            ],
                        },
                    ),
                    (
                        "package",
                        {
                            "size_code": "L",
                            "name": "باقة الجناح الملكي بطابقين (L)",
                            "dimensions": "3.8 م × 3.2 م · ارتفاع 3.3 م مع ميزانين علوي (12.2 م²)",
                            "starting_price_egp": Decimal("295000.00"),
                            "lead_time_weeks": 8,
                            "highlights": [
                                "سلم داخلي آمن لطابق ميزانين علوي وشرفة جولييت",
                                "عزل حراري وصوتي كامل مع وحدة تكييف مخفية وورق حائط مخصص",
                                "شامل طقم أثاث داخلي كامل (مقعد قراءة وطاولة ضيافة وكراسي)",
                            ],
                        },
                    ),
                ],
                "body": [
                    (
                        "rich_paragraph",
                        "<p>صُمم بيت حديقة ليلى ليتناغم مع حدائق الفيلات في ميفيدا والقطامية والشيخ زايد، حيث يتم تصنيع الهيكل الخشبي المعالج بدقة في ورشنا ثم تركيبه في الموقع مع عزل حراري كامل وتأسيس كهرباء وإضاءة آمنة.</p>",
                    ),
                ],
            },
        )
        playhouse_ar.gallery_images.all().delete()
        for idx, (g_img, cap) in enumerate(
            [
                (img_playhouse_cover, "واجهة بيت الحديقة النهارية مع المظلة المقلمة وفوانيس النحاس وركن القراءة."),
                (img_playhouse_real_1, "لقطة مسائية من التنفيذ الفعلي في الحديقة توضح الإضاءة الدافئة والشرفة الخشبية."),
                (img_playhouse_real_2, "تفاصيل النجارة الخارجية المموجة ومقعد الشرفة المصمم خصيصاً."),
            ]
        ):
            PlayhouseGalleryImage.objects.create(page=playhouse_ar, sort_order=idx, image=g_img, caption=cap)

        # --- Candy Land Commercial Venue (EN & AR) ---
        commercial_en = upsert_child_page(
            portfolio_en,
            CommercialCaseStudyPage,
            {"locale": en_locale, "slug": "candy-land-commercial-venue"},
            {
                "translation_key": commercial_key,
                "title": "Candy Land Commercial Venue",
                "client_name": "Candy Land Egypt — Trivium Flagship",
                "location": "Trivium Square, Fifth Settlement, New Cairo",
                "venue_category": "Experiential Confectionery, Kids Activity Hub & Beauty Salon",
                "area_sqm": Decimal("420.0"),
                "completion_year": 2025,
                "scope_summary": "Turnkey Concept Creation, Architectural Zoning, Custom Sculptural Props, Millwork & MEP Execution",
                "cover_image": img_candyland_cover,
                "body": [
                    (
                        "rich_paragraph",
                        "<p>Conceived and executed from scratch by Afaf Grece at Trivium Square in New Cairo, Egypt's flagship Candy Land merges a sculptural confectionery boutique, interactive children's party zones, and a dedicated mini beauty salon into one cohesive 420 sqm destination for the entire family.</p>",
                    ),
                    (
                        "pull_quote",
                        {
                            "quote": "The most joyful, ambitious, and rewarding turnkey commercial world we have ever built from scratch.",
                            "attribution": "Eng. Afaf Grece",
                        },
                    ),
                ],
            },
        )
        commercial_en.gallery_images.all().delete()
        for idx, (g_img, cap) in enumerate(
            [
                (img_candyland_cover, "Arched pastel retail promenade, custom terrazzo confectionery islands, and illuminated beauty stations."),
                (img_candyland_real_1, "Main experiential hall at Trivium featuring bespoke candy sculptures and themed pavilions."),
                (img_candyland_real_2, "Custom architectural storefronts and color-blocked circulation pathways executed on site."),
            ]
        ):
            CommercialGalleryImage.objects.create(page=commercial_en, sort_order=idx, image=g_img, caption=cap)

        commercial_ar = upsert_child_page(
            portfolio_ar,
            CommercialCaseStudyPage,
            {"locale": ar_locale, "slug": "candy-land-commercial-venue"},
            {
                "translation_key": commercial_key,
                "title": "مشروع Candy Land التجاري — تريفيوم",
                "client_name": "Candy Land Egypt — فرع تريفيوم الرئيسي",
                "location": "تريفيوم مول، التجمع الخامس، القاهرة الجديدة",
                "venue_category": "وجهة حلويات تفاعلية وأنشطة أطفال وبيوتي صالون",
                "area_sqm": Decimal("420.0"),
                "completion_year": 2025,
                "scope_summary": "ابتكار الفكرة، التصميم المعماري، تصنيع الديكورات المجسمة والنجارة، والتنفيذ المتكامل من الصفر",
                "cover_image": img_candyland_cover,
                "body": [
                    (
                        "rich_paragraph",
                        "<p>تجربة تجارية متكاملة صممتها ونفذتها المهندسة عفاف جريس من الصفر في تريفيوم التجمع الخامس على مساحة 420 متر مربع، تجمع بين عالم الحلويات التفاعلي، مناطق احتفالات وأنشطة الأطفال، وركن بيوتي صالون متكامل بتفاصيل معمارية مبهجة.</p>",
                    ),
                    (
                        "pull_quote",
                        {
                            "quote": "فخورة وسعيدة إني صممت ونفذت بكل حب وشغف أول تجربة مختلفة لأكبر Candy Land في مصر — مغامرة لكل العيلة.",
                            "attribution": "م. عفاف جريس",
                        },
                    ),
                ],
            },
        )
        commercial_ar.gallery_images.all().delete()
        for idx, (g_img, cap) in enumerate(
            [
                (img_candyland_cover, "الأقواس المعمارية ووحدات عرض الحلويات التيرازو وركن البيوتي صالون المضيء."),
                (img_candyland_real_1, "القاعة التفاعلية الرئيسية في تريفيوم بالتجمع الخامس مع المجسمات المصنعة خصيصاً."),
                (img_candyland_real_2, "واجهات الأركان الداخلية ومسارات الحركة الملونة المنفذة بالكامل بواسطة فريقنا."),
            ]
        ):
            CommercialGalleryImage.objects.create(page=commercial_ar, sort_order=idx, image=g_img, caption=cap)

        self.stdout.write(
            self.style.SUCCESS(
                "Successfully seeded Afaf Grece bilingual (EN/AR) portfolio pages, 4 furniture products, variants, and WebP-ready studio images."
            )
        )
