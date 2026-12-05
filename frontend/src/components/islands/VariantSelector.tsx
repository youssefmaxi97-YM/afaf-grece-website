import { useState } from "preact/hooks";
import { addCartItem, type CartVariant } from "../../stores/cart";
import { $cartOpen } from "../../stores/ui";
import { formatEGP, UI_COPY, type Locale } from "../../i18n/ui";

interface Props {
  lang: Locale;
  variants: CartVariant[];
  isMadeToOrder: boolean;
  leadTimeWeeks: number;
}

export default function VariantSelector({
  lang,
  variants,
  isMadeToOrder,
  leadTimeWeeks,
}: Props) {
  const copy = UI_COPY[lang].shop;
  const [selectedIdx, setSelectedIdx] = useState<number>(0);
  const [customName, setCustomName] = useState<string>("");
  const [quantity, setQuantity] = useState<number>(1);
  const [adding, setAdding] = useState<boolean>(false);
  const [error, setError] = useState<string>("");

  const activeVariant = variants[selectedIdx] || variants[0];
  if (!activeVariant) return null;

  async function handleAddToBag(e: Event) {
    e.preventDefault();
    setAdding(true);
    setError("");
    try {
      await addCartItem(
        activeVariant.id,
        quantity,
        activeVariant.allow_custom_name ? customName : ""
      );
      $cartOpen.set(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add item to bag.");
    } finally {
      setAdding(false);
    }
  }

  return (
    <form onSubmit={handleAddToBag} class="space-y-6 text-start">
      {/* Price & Fulfillment Badge */}
      <div class="flex flex-wrap items-baseline justify-between gap-3 border-b border-rose/35 pb-5">
        <p id="variant-active-price" class="font-serif text-3xl font-semibold text-ink sm:text-4xl">
          {formatEGP(activeVariant.price_egp, lang)}
        </p>

        <span class="rounded-full bg-surface px-3.5 py-1 text-xs font-medium text-ink">
          {isMadeToOrder
            ? `${leadTimeWeeks} ${copy.leadTimeWeeks}`
            : copy.inStockReady}
        </span>
      </div>

      {/* Swatch Selector */}
      <div>
        <div class="flex items-center justify-between text-xs font-medium text-muted">
          <span>{copy.selectFinish}</span>
          <span>SKU: {activeVariant.sku}</span>
        </div>

        <div class="mt-3 grid gap-3 sm:grid-cols-2">
          {variants.map((v, idx) => {
            const isSelected = idx === selectedIdx;
            return (
              <button
                key={v.id}
                type="button"
                onClick={() => setSelectedIdx(idx)}
                class={`flex items-center gap-3 rounded-2xl border p-3.5 text-start transition ${
                  isSelected
                    ? "border-accent bg-surface shadow-soft"
                    : "border-rose/40 bg-canvas hover:border-rose"
                }`}
              >
                <span
                  class="h-6 w-6 shrink-0 rounded-full border border-ink/15"
                  style={{ backgroundColor: v.color_hex }}
                />
                <div class="min-w-0 flex-1">
                  <p class="truncate text-sm font-medium text-ink">{v.color}</p>
                  <p class="truncate text-xs text-muted">{v.size}</p>
                </div>
              </button>
            );
          })}
        </div>

        <p class="mt-2 text-xs text-muted">{activeVariant.material_fabric}</p>
      </div>

      {/* Conditional Child's Name Personalization Input */}
      {activeVariant.allow_custom_name && (
        <div class="rounded-2xl border border-rose/45 bg-surface/70 p-4">
          <label
            for="custom-child-name-input"
            class="block text-xs font-semibold uppercase tracking-wider text-ink"
          >
            {copy.personalizeLabel}
          </label>
          <input
            id="custom-child-name-input"
            type="text"
            maxLength={60}
            placeholder={copy.personalizePlaceholder}
            value={customName}
            onInput={(e) => setCustomName((e.target as HTMLInputElement).value)}
            class="mt-2 w-full rounded-xl border border-rose/60 bg-canvas px-4 py-2.5 text-sm text-ink placeholder:text-muted/65 focus:border-accent focus:outline-none"
          />
          <p class="mt-1.5 text-xs text-muted">{copy.personalizeHint}</p>
        </div>
      )}

      {error && (
        <p class="rounded-xl bg-blush/60 px-4 py-2 text-xs text-ink">{error}</p>
      )}

      {/* Quantity & Add to Cart CTA */}
      <div class="flex flex-col gap-3 sm:flex-row">
        <div class="inline-flex items-center justify-between rounded-full border border-rose/60 bg-surface/60 px-4 py-2.5 sm:w-32">
          <button
            type="button"
            onClick={() => setQuantity((q) => Math.max(1, q - 1))}
            class="text-base font-medium text-ink hover:text-accent"
            aria-label="Decrease quantity"
          >
            −
          </button>
          <span class="text-sm font-semibold text-ink">{quantity}</span>
          <button
            type="button"
            onClick={() => setQuantity((q) => q + 1)}
            class="text-base font-medium text-ink hover:text-accent"
            aria-label="Increase quantity"
          >
            +
          </button>
        </div>

        <button
          id="add-to-bag-btn"
          type="submit"
          disabled={adding}
          class="flex-1 rounded-full bg-accent px-8 py-3.5 text-sm font-medium text-white shadow-soft transition hover:bg-accent-hover disabled:opacity-60"
        >
          {adding ? "..." : copy.addToCart}
        </button>
      </div>

      {isMadeToOrder && (
        <p class="text-xs text-muted">{copy.depositNote}</p>
      )}
    </form>
  );
}
