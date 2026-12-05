import { useMemo, useState } from "preact/hooks";
import type { CategoryDTO, ProductDTO } from "../../lib/api";
import { formatEGP, UI_COPY, type Locale } from "../../i18n/ui";

interface Props {
  lang: Locale;
  products: ProductDTO[];
  categories: CategoryDTO[];
}

export default function CollectionFilter({ lang, products, categories }: Props) {
  const copy = UI_COPY[lang].shop;

  const [roomFilter, setRoomFilter] = useState<string>("ALL");
  const [categoryFilter, setCategoryFilter] = useState<string>("ALL");
  const [colorFilter, setColorFilter] = useState<string>("ALL");
  const [fulfillmentFilter, setFulfillmentFilter] = useState<string>("ALL");

  const availableColors = useMemo(() => {
    const map = new Map<string, string>();
    for (const p of products) {
      for (const v of p.variants) {
        if (!map.has(v.color)) {
          map.set(v.color, v.color_hex);
        }
      }
    }
    return Array.from(map.entries());
  }, [products]);

  const filteredProducts = useMemo(() => {
    return products.filter((p) => {
      if (roomFilter !== "ALL" && p.category.room_scope !== roomFilter) {
        return false;
      }
      if (categoryFilter !== "ALL" && p.category.slug !== categoryFilter) {
        return false;
      }
      if (colorFilter !== "ALL" && !p.variants.some((v) => v.color === colorFilter)) {
        return false;
      }
      if (fulfillmentFilter === "READY" && p.is_made_to_order) {
        return false;
      }
      if (fulfillmentFilter === "MTO" && !p.is_made_to_order) {
        return false;
      }
      return true;
    });
  }, [products, roomFilter, categoryFilter, colorFilter, fulfillmentFilter]);

  return (
    <div class="space-y-10">
      {/* Editorial Filter Bar */}
      <div class="grid gap-4 rounded-3xl border border-rose/35 bg-surface/75 p-5 sm:grid-cols-2 lg:grid-cols-4">
        <div class="text-start">
          <label class="block text-[11px] font-semibold uppercase tracking-wider text-muted">
            {copy.allRooms}
          </label>
          <select
            id="filter-room-select"
            value={roomFilter}
            onChange={(e) => setRoomFilter((e.target as HTMLSelectElement).value)}
            class="mt-1.5 w-full rounded-xl border border-rose/50 bg-canvas px-3.5 py-2 text-sm text-ink focus:border-accent focus:outline-none"
          >
            <option value="ALL">{copy.allRooms}</option>
            <option value="BEDROOM">{UI_COPY[lang].nav.bedrooms}</option>
            <option value="PLAYHOUSE">{UI_COPY[lang].nav.playhouses}</option>
            <option value="DECOR">Lounge & Accents</option>
          </select>
        </div>

        <div class="text-start">
          <label class="block text-[11px] font-semibold uppercase tracking-wider text-muted">
            {copy.allCategories}
          </label>
          <select
            id="filter-category-select"
            value={categoryFilter}
            onChange={(e) => setCategoryFilter((e.target as HTMLSelectElement).value)}
            class="mt-1.5 w-full rounded-xl border border-rose/50 bg-canvas px-3.5 py-2 text-sm text-ink focus:border-accent focus:outline-none"
          >
            <option value="ALL">{copy.allCategories}</option>
            {categories.map((c) => (
              <option key={c.id} value={c.slug}>
                {c.name}
              </option>
            ))}
          </select>
        </div>

        <div class="text-start">
          <label class="block text-[11px] font-semibold uppercase tracking-wider text-muted">
            {copy.allColors}
          </label>
          <select
            id="filter-color-select"
            value={colorFilter}
            onChange={(e) => setColorFilter((e.target as HTMLSelectElement).value)}
            class="mt-1.5 w-full rounded-xl border border-rose/50 bg-canvas px-3.5 py-2 text-sm text-ink focus:border-accent focus:outline-none"
          >
            <option value="ALL">{copy.allColors}</option>
            {availableColors.map(([colorName]) => (
              <option key={colorName} value={colorName}>
                {colorName}
              </option>
            ))}
          </select>
        </div>

        <div class="text-start">
          <label class="block text-[11px] font-semibold uppercase tracking-wider text-muted">
            {copy.fulfillmentAll}
          </label>
          <select
            id="filter-fulfillment-select"
            value={fulfillmentFilter}
            onChange={(e) => setFulfillmentFilter((e.target as HTMLSelectElement).value)}
            class="mt-1.5 w-full rounded-xl border border-rose/50 bg-canvas px-3.5 py-2 text-sm text-ink focus:border-accent focus:outline-none"
          >
            <option value="ALL">{copy.fulfillmentAll}</option>
            <option value="READY">{copy.readyToShip}</option>
            <option value="MTO">{copy.madeToOrder}</option>
          </select>
        </div>
      </div>

      {/* Product Grid */}
      <div class="grid gap-8 sm:grid-cols-2 lg:grid-cols-2">
        {filteredProducts.map((product) => {
          const thumb =
            product.featured_image?.thumb_webp_url ||
            product.featured_image?.webp_url ||
            product.featured_image?.url ||
            "";
          return (
            <article
              key={product.id}
              class="group flex flex-col overflow-hidden rounded-3xl border border-rose/30 bg-surface/55 transition duration-300 hover:shadow-soft"
            >
              <a
                href={`/${lang}/shop/${product.slug}`}
                class="relative aspect-[4/3] overflow-hidden bg-surface"
              >
                {thumb && (
                  <img
                    src={thumb}
                    alt={product.name}
                    loading="lazy"
                    class="h-full w-full object-cover transition duration-500 group-hover:scale-105"
                  />
                )}
                <div class="absolute start-4 top-4 flex flex-wrap gap-2">
                  <span class="rounded-full bg-canvas/95 px-3 py-1 text-[11px] font-medium text-ink shadow-sm">
                    {product.is_made_to_order ? copy.madeToOrder : copy.readyToShip}
                  </span>
                  {product.has_custom_name_option && (
                    <span class="rounded-full bg-blush/95 px-3 py-1 text-[11px] font-medium text-ink shadow-sm">
                      {copy.personalizable}
                    </span>
                  )}
                </div>
              </a>

              <div class="flex flex-1 flex-col justify-between p-6 text-start">
                <div>
                  <p class="text-xs uppercase tracking-[0.14em] text-muted">
                    {product.category.name}
                  </p>
                  <h3 class="mt-1.5 font-serif text-2xl font-medium text-ink">
                    <a
                      href={`/${lang}/shop/${product.slug}`}
                      class="transition hover:text-accent"
                    >
                      {product.name}
                    </a>
                  </h3>
                  <p class="mt-2 line-clamp-2 text-sm leading-relaxed text-muted">
                    {product.short_tagline}
                  </p>
                </div>

                <div class="mt-6 flex items-center justify-between border-t border-rose/25 pt-4">
                  <div>
                    <span class="text-xs text-muted">{copy.startingFrom} </span>
                    <span class="text-base font-semibold text-ink">
                      {formatEGP(product.starting_price_egp, lang)}
                    </span>
                  </div>

                  <a
                    href={`/${lang}/shop/${product.slug}`}
                    class="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-accent transition hover:text-accent-hover"
                  >
                    <span>{copy.viewPiece}</span>
                    <span class="rtl:rotate-180" aria-hidden="true">→</span>
                  </a>
                </div>
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
}
