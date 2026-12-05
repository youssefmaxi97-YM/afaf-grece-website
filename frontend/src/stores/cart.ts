import { atom } from "nanostores";

export interface ImagePayload {
  id?: number;
  url: string;
  alt: string;
  width: number;
  height: number;
  webp_url: string;
  thumb_webp_url?: string;
}

export interface CartVariant {
  id: number;
  sku: string;
  color: string;
  color_hex: string;
  material_fabric: string;
  size: string;
  price_egp: string;
  stock_qty: number;
  allow_custom_name: boolean;
}

export interface CartItem {
  id: number;
  variant: CartVariant;
  product_name: string;
  product_slug: string;
  is_made_to_order: boolean;
  lead_time_weeks: number;
  image: ImagePayload | null;
  quantity: number;
  custom_name_text: string;
  line_total_egp: string;
}

export interface CartState {
  id: string;
  items: CartItem[];
  subtotal_egp: string;
  has_made_to_order: boolean;
  total_quantity: number;
}

const CART_STORAGE_KEY = "afaf_grece_cart_id";

export const $cart = atom<CartState>({
  id: "",
  items: [],
  subtotal_egp: "0.00",
  has_made_to_order: false,
  total_quantity: 0,
});

export const $cartLoading = atom<boolean>(false);

function getStoredCartId(): string {
  if (typeof window === "undefined") return "";
  return window.localStorage.getItem(CART_STORAGE_KEY) || "";
}

function saveCartId(id: string) {
  if (typeof window === "undefined" || !id) return;
  window.localStorage.setItem(CART_STORAGE_KEY, id);
}

export async function fetchCart(): Promise<CartState> {
  const storedId = getStoredCartId();
  const headers: Record<string, string> = {};
  if (storedId) headers["X-Cart-ID"] = storedId;

  const res = await fetch("/api/v1/cart/", { headers });
  if (!res.ok) throw new Error("Failed to load cart");
  const data: CartState = await res.json();
  saveCartId(data.id);
  $cart.set(data);
  return data;
}

export async function addCartItem(
  variantId: number,
  quantity = 1,
  customNameText = ""
): Promise<CartState> {
  $cartLoading.set(true);
  try {
    const storedId = getStoredCartId() || $cart.get().id;
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (storedId) headers["X-Cart-ID"] = storedId;

    const res = await fetch("/api/v1/cart/", {
      method: "POST",
      headers,
      body: JSON.stringify({
        cart_id: storedId || undefined,
        variant_id: variantId,
        quantity,
        custom_name_text: customNameText.trim(),
      }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(JSON.stringify(err));
    }
    const data: CartState = await res.json();
    saveCartId(data.id);
    $cart.set(data);
    return data;
  } finally {
    $cartLoading.set(false);
  }
}

export async function updateCartItemQty(itemId: number, quantity: number): Promise<void> {
  const storedId = getStoredCartId() || $cart.get().id;
  if (!storedId) return;
  $cartLoading.set(true);
  try {
    const res = await fetch("/api/v1/cart/", {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        "X-Cart-ID": storedId,
      },
      body: JSON.stringify({ item_id: itemId, quantity }),
    });
    if (res.ok) {
      const data: CartState = await res.json();
      $cart.set(data);
    }
  } finally {
    $cartLoading.set(false);
  }
}

export async function removeCartItem(itemId: number): Promise<void> {
  const storedId = getStoredCartId() || $cart.get().id;
  if (!storedId) return;
  $cartLoading.set(true);
  try {
    const res = await fetch(`/api/v1/cart/?item_id=${itemId}`, {
      method: "DELETE",
      headers: { "X-Cart-ID": storedId },
    });
    if (res.ok) {
      const data: CartState = await res.json();
      $cart.set(data);
    }
  } finally {
    $cartLoading.set(false);
  }
}

export function resetClientCart() {
  if (typeof window !== "undefined") {
    window.localStorage.removeItem(CART_STORAGE_KEY);
  }
  $cart.set({
    id: "",
    items: [],
    subtotal_egp: "0.00",
    has_made_to_order: false,
    total_quantity: 0,
  });
}
