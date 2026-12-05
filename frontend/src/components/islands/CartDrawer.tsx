import { useStore } from "@nanostores/preact";
import {
  $cart,
  $cartLoading,
  removeCartItem,
  updateCartItemQty,
} from "../../stores/cart";
import { $cartOpen } from "../../stores/ui";
import { formatEGP, UI_COPY, type Locale } from "../../i18n/ui";

interface Props {
  lang: Locale;
}

export default function CartDrawer({ lang }: Props) {
  const isOpen = useStore($cartOpen);
  const cart = useStore($cart);
  const loading = useStore($cartLoading);
  const copy = UI_COPY[lang].cart;

  if (!isOpen) return null;

  return (
    <div
      id="cart-drawer-backdrop"
      class="fixed inset-0 z-50 flex justify-end bg-ink/45 backdrop-blur-[2px]"
      role="dialog"
      aria-modal="true"
      aria-label={copy.title}
    >
      <div
        class="fixed inset-0"
        onClick={() => $cartOpen.set(false)}
        aria-hidden="true"
      />

      <aside class="relative z-10 flex h-full w-full max-w-md flex-col bg-canvas shadow-drawer">
        {/* Drawer Header */}
        <div class="flex items-center justify-between border-b border-rose/35 px-6 py-5">
          <h2 class="font-serif text-2xl font-medium text-ink">{copy.title}</h2>
          <button
            id="cart-drawer-close"
            type="button"
            onClick={() => $cartOpen.set(false)}
            class="rounded-full p-2 text-muted transition hover:bg-surface hover:text-ink"
            aria-label="Close bag"
          >
            ✕
          </button>
        </div>

        {/* Drawer Body */}
        <div class="flex-1 overflow-y-auto px-6 py-5">
          {cart.items.length === 0 ? (
            <div class="flex h-full flex-col items-center justify-center gap-4 text-center">
              <p class="text-sm text-muted">{copy.empty}</p>
              <a
                href={`/${lang}/shop/`}
                onClick={() => $cartOpen.set(false)}
                class="rounded-full bg-accent px-6 py-2.5 text-sm font-medium text-white transition hover:bg-accent-hover"
              >
                {copy.exploreShop}
              </a>
            </div>
          ) : (
            <ul class="space-y-4">
              {cart.items.map((item) => {
                const thumb =
                  item.image?.thumb_webp_url || item.image?.webp_url || item.image?.url || "";
                return (
                  <li
                    key={item.id}
                    class="flex gap-4 rounded-2xl border border-rose/30 bg-surface/65 p-3.5"
                  >
                    {thumb && (
                      <img
                        src={thumb}
                        alt={item.product_name}
                        loading="lazy"
                        class="h-20 w-20 shrink-0 rounded-xl object-cover"
                      />
                    )}

                    <div class="min-w-0 flex-1 text-start">
                      <a
                        href={`/${lang}/shop/${item.product_slug}`}
                        class="block truncate font-medium text-ink hover:text-accent"
                      >
                        {item.product_name}
                      </a>
                      <p class="mt-0.5 text-xs text-muted">
                        {item.variant.color} · {item.variant.size}
                      </p>

                      {item.custom_name_text && (
                        <p
                          data-testid="cart-item-custom-name"
                          class="mt-1.5 inline-block rounded-full bg-blush/65 px-2.5 py-0.5 text-xs font-medium text-ink"
                        >
                          {copy.personalizedPrefix} “{item.custom_name_text}”
                        </p>
                      )}

                      <div class="mt-3 flex items-center justify-between gap-2">
                        <div class="inline-flex items-center rounded-full border border-rose/50 bg-canvas">
                          <button
                            type="button"
                            disabled={loading}
                            onClick={() => updateCartItemQty(item.id, item.quantity - 1)}
                            class="px-2.5 py-0.5 text-sm text-ink hover:text-accent"
                            aria-label="Decrease quantity"
                          >
                            −
                          </button>
                          <span class="px-2 text-xs font-semibold text-ink">
                            {item.quantity}
                          </span>
                          <button
                            type="button"
                            disabled={loading}
                            onClick={() => updateCartItemQty(item.id, item.quantity + 1)}
                            class="px-2.5 py-0.5 text-sm text-ink hover:text-accent"
                            aria-label="Increase quantity"
                          >
                            +
                          </button>
                        </div>

                        <div class="text-end">
                          <p class="text-sm font-semibold text-ink">
                            {formatEGP(item.line_total_egp, lang)}
                          </p>
                          <button
                            type="button"
                            disabled={loading}
                            onClick={() => removeCartItem(item.id)}
                            class="text-[11px] text-muted underline hover:text-accent"
                          >
                            {copy.remove}
                          </button>
                        </div>
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        {/* Drawer Footer */}
        {cart.items.length > 0 && (
          <div class="border-t border-rose/35 bg-surface/80 px-6 py-5">
            {cart.has_made_to_order && (
              <p class="mb-3 rounded-xl bg-blush/45 px-3.5 py-2 text-xs leading-relaxed text-ink">
                {copy.depositBanner}
              </p>
            )}

            <div class="flex items-center justify-between text-base font-semibold text-ink">
              <span>{copy.subtotal}</span>
              <span>{formatEGP(cart.subtotal_egp, lang)}</span>
            </div>

            <a
              id="cart-drawer-checkout-link"
              href={`/${lang}/checkout`}
              onClick={() => $cartOpen.set(false)}
              class="mt-4 flex w-full items-center justify-center rounded-full bg-accent px-6 py-3.5 text-sm font-medium text-white transition hover:bg-accent-hover"
            >
              {copy.checkoutCta}
            </a>
          </div>
        )}
      </aside>
    </div>
  );
}
