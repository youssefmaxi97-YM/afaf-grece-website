import { useEffect } from "preact/hooks";
import { useStore } from "@nanostores/preact";
import { $cart, fetchCart } from "../../stores/cart";
import { $cartOpen } from "../../stores/ui";

interface Props {
  label: string;
}

export default function CartTriggerButton({ label }: Props) {
  const cart = useStore($cart);

  useEffect(() => {
    fetchCart().catch(() => {
      /* Cart initializes lazily on first API reach */
    });
  }, []);

  return (
    <button
      id="header-cart-trigger"
      type="button"
      onClick={() => $cartOpen.set(true)}
      class="inline-flex items-center gap-2 rounded-full bg-accent px-4 py-1.5 text-xs font-medium text-white transition hover:bg-accent-hover sm:text-sm"
      aria-label={label}
    >
      <svg
        class="h-4 w-4"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
        stroke-width="1.8"
        aria-hidden="true"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          d="M15.75 10.5V6a3.75 3.75 0 10-7.5 0v4.5m11.356-1.993l1.263 12c.07.665-.45 1.243-1.119 1.243H4.25a1.125 1.125 0 01-1.12-1.243l1.264-12A1.125 1.125 0 015.513 7.5h12.974c.576 0 1.059.435 1.119 1.007z"
        />
      </svg>
      <span>{label}</span>
      <span
        id="header-cart-count"
        class="inline-flex h-5 min-w-[1.25rem] items-center justify-center rounded-full bg-white/20 px-1.5 text-[11px] font-semibold"
      >
        {cart.total_quantity}
      </span>
    </button>
  );
}
