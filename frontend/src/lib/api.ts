import type { Locale } from "../i18n/ui";
import type { ImagePayload, CartVariant } from "../stores/cart";

export interface CategoryDTO {
  id: number;
  name: string;
  slug: string;
  room_scope: "BEDROOM" | "PLAYHOUSE" | "COMMERCIAL" | "DECOR";
  description: string;
  hero_image: ImagePayload | null;
  language: string;
}

export interface ProductGalleryItem {
  id: number;
  alt_text: string;
  image: ImagePayload | null;
}

export interface ProductDTO {
  id: number;
  name: string;
  slug: string;
  short_tagline: string;
  base_description: string;
  dimensions: string;
  care_guide: string;
  lead_time_weeks: number;
  is_made_to_order: boolean;
  featured_image: ImagePayload | null;
  gallery_images: ProductGalleryItem[];
  variants: CartVariant[];
  starting_price_egp: string;
  has_custom_name_option: boolean;
  category: CategoryDTO;
  language: string;
}

export interface EditorialBlock {
  type: "rich_paragraph" | "pull_quote" | "full_bleed_image";
  html?: string;
  quote?: string;
  attribution?: string;
  image?: ImagePayload | null;
  caption?: string;
}

export interface GalleryPhotoDTO {
  id: number;
  caption: string;
  image: ImagePayload | null;
}

export interface PlayhousePackageDTO {
  size_code: "S" | "M" | "L";
  name: string;
  dimensions: string;
  starting_price_egp: string;
  lead_time_weeks: number;
  highlights: string[];
}

export interface RoomProjectDTO {
  id: number;
  project_kind: "room";
  title: string;
  slug: string;
  subtitle: string;
  theme_tags: string[];
  client_story_label: string;
  dimensions_sqm: string | null;
  location: string;
  cover_image: ImagePayload | null;
  body?: EditorialBlock[];
  gallery_images?: GalleryPhotoDTO[];
  shoppable_products?: {
    placement_note: string;
    product: ProductDTO;
  }[];
  language: string;
}

export interface PlayhouseProjectDTO {
  id: number;
  project_kind: "playhouse";
  title: string;
  slug: string;
  subtitle: string;
  architectural_style: string;
  weatherproofing_spec: string;
  cover_image: ImagePayload | null;
  size_packages: PlayhousePackageDTO[];
  body?: EditorialBlock[];
  gallery_images?: GalleryPhotoDTO[];
  language: string;
}

export interface CommercialProjectDTO {
  id: number;
  project_kind: "commercial";
  title: string;
  slug: string;
  client_name: string;
  location: string;
  venue_category: string;
  area_sqm: string | null;
  completion_year: number;
  scope_summary: string;
  cover_image: ImagePayload | null;
  body?: EditorialBlock[];
  gallery_images?: GalleryPhotoDTO[];
  language: string;
}

export type AnyProjectDTO = RoomProjectDTO | PlayhouseProjectDTO | CommercialProjectDTO;

export interface HomeFeedDTO {
  language: string;
  hero: {
    tagline: string;
    primary_cta_label: string;
    secondary_cta_label: string;
    studio_location_badge: string;
  };
  trust_strip: { value: string; label: string }[];
  featured_collections: {
    title: string;
    subtitle: string;
    category_slug: string;
    image: ImagePayload | null;
    link_url: string;
  }[];
  shoppable_lookbooks: {
    room_title: string;
    caption: string;
    room_image: ImagePayload | null;
    project_url: string;
    hotspots: {
      product_slug: string;
      label: string;
      price_egp: string;
      x_percent: number;
      y_percent: number;
    }[];
  }[];
  projects: {
    rooms: RoomProjectDTO[];
    playhouses: PlayhouseProjectDTO[];
    commercial: CommercialProjectDTO[];
  };
  featured_products: ProductDTO[];
}

const SERVER_BACKEND_ORIGIN =
  import.meta.env.BACKEND_ORIGIN || "http://127.0.0.1:8000";

async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${SERVER_BACKEND_ORIGIN}${path}`);
  if (!res.ok) {
    throw new Error(`API error ${res.status} on ${path}`);
  }
  return (await res.json()) as T;
}

export async function getHomeFeed(lang: Locale): Promise<HomeFeedDTO> {
  return apiGet<HomeFeedDTO>(`/api/v1/home/?lang=${lang}`);
}

export async function getPortfolioList(
  lang: Locale
): Promise<{ language: string; count: number; results: AnyProjectDTO[] }> {
  return apiGet(`/api/v1/portfolio/?lang=${lang}`);
}

export async function getProjectBySlug<T extends AnyProjectDTO>(
  slug: string,
  lang: Locale
): Promise<T> {
  return apiGet<T>(`/api/v1/portfolio/${slug}/?lang=${lang}`);
}

export async function getCategories(lang: Locale): Promise<CategoryDTO[]> {
  return apiGet<CategoryDTO[]>(`/api/v1/categories/?lang=${lang}`);
}

export async function getProducts(lang: Locale): Promise<ProductDTO[]> {
  return apiGet<ProductDTO[]>(`/api/v1/products/?lang=${lang}`);
}

export async function getProductBySlug(
  slug: string,
  lang: Locale
): Promise<ProductDTO> {
  return apiGet<ProductDTO>(`/api/v1/products/${slug}/?lang=${lang}`);
}
