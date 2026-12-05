import { useEffect, useState } from "preact/hooks";
import { useStore } from "@nanostores/preact";
import { $cart, fetchCart, resetClientCart } from "../../stores/cart";
import { formatEGP, UI_COPY, type Locale } from "../../i18n/ui";

interface Props {
  lang: Locale;
}

interface OrderSuccess {
  order_number: string;
  status: string;
  subtotal_egp: string;
  amount_due_now_egp: string;
  payment_method: string;
}

export default function CheckoutForm({ lang }: Props) {
  const cart = useStore($cart);
  const copy = UI_COPY[lang].checkout;
  const cartCopy = UI_COPY[lang].cart;

  const [customerName, setCustomerName] = useState("");
  const [customerEmail, setCustomerEmail] = useState("");
  const [customerPhone, setCustomerPhone] = useState("");
  const [governorate, setGovernorate] = useState("Cairo");
  const [shippingAddress, setShippingAddress] = useState("");
  const [paymentMethod, setPaymentMethod] = useState("DEPOSIT_50_PERCENT");
  const [notes, setNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [confirmed, setConfirmed] = useState<OrderSuccess | null>(null);

  useEffect(() => {
    fetchCart().catch(() => {});
  }, []);

  const subtotalNum = parseFloat(cart.subtotal_egp || "0");
  const dueNow =
    paymentMethod === "DEPOSIT_50_PERCENT" ? subtotalNum * 0.5 : subtotalNum;

  async function handleSubmit(e: Event) {
    e.preventDefault();
    if (cart.items.length === 0) return;
    setSubmitting(true);
    setErrorMsg("");
    try {
      const res = await fetch("/api/v1/orders/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          customer_name: customerName.trim(),
          customer_email: customerEmail.trim(),
          customer_phone: customerPhone.trim(),
          governorate: governorate.trim(),
          shipping_address: shippingAddress.trim(),
          payment_method: paymentMethod,
          notes: notes.trim(),
          cart_id: cart.id || undefined,
          items: cart.items.map((it) => ({
            variant_id: it.variant.id,
            quantity: it.quantity,
            custom_name_text: it.custom_name_text || "",
          })),
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        const firstErr = Object.values(err).flat()[0];
        throw new Error(
          typeof firstErr === "string" ? firstErr : "Please verify all required fields."
        );
      }
      const orderData: OrderSuccess = await res.json();
      setConfirmed(orderData);
      resetClientCart();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Order failed.");
    } finally {
      setSubmitting(false);
    }
  }

  if (confirmed) {
    return (
      <div
        id="order-confirmation-card"
        class="mx-auto max-w-2xl rounded-3xl border border-rose/45 bg-surface p-8 text-start shadow-soft sm:p-10"
      >
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-accent">
          {copy.orderConfirmed}
        </p>
        <h2 class="mt-2 font-serif text-3xl font-semibold text-ink">
          #{confirmed.order_number}
        </h2>
        <p class="mt-3 text-sm leading-relaxed text-muted">
          {copy.dueNow}:{" "}
          <strong class="text-ink">
            {formatEGP(confirmed.amount_due_now_egp, lang)}
          </strong>{" "}
          ({confirmed.payment_method})
        </p>
        <a
          href={`/${lang}/shop/`}
          class="mt-6 inline-flex rounded-full bg-accent px-6 py-3 text-sm font-medium text-white transition hover:bg-accent-hover"
        >
          {cartCopy.exploreShop}
        </a>
      </div>
    );
  }

  if (cart.items.length === 0) {
    return (
      <div class="mx-auto max-w-lg rounded-3xl border border-rose/35 bg-surface/65 p-10 text-center">
        <p class="text-base text-muted">{cartCopy.empty}</p>
        <a
          href={`/${lang}/shop/`}
          class="mt-5 inline-flex rounded-full bg-accent px-6 py-3 text-sm font-medium text-white hover:bg-accent-hover"
        >
          {cartCopy.exploreShop}
        </a>
      </div>
    );
  }

  return (
    <div class="grid gap-10 lg:grid-cols-12">
      <form onSubmit={handleSubmit} class="space-y-6 text-start lg:col-span-7">
        {errorMsg && (
          <p class="rounded-2xl bg-blush/60 px-4 py-3 text-xs font-medium text-ink">
            {errorMsg}
          </p>
        )}

        <div class="rounded-3xl border border-rose/35 bg-surface/55 p-6 sm:p-8">
          <h2 class="font-serif text-2xl font-medium text-ink">
            {copy.customerDetails}
          </h2>

          <div class="mt-5 grid gap-4 sm:grid-cols-2">
            <div>
              <label class="block text-xs font-medium text-ink">{copy.fullName}</label>
              <input
                id="checkout-name"
                type="text"
                required
                value={customerName}
                onInput={(e) => setCustomerName((e.target as HTMLInputElement).value)}
                class="mt-1.5 w-full rounded-xl border border-rose/55 bg-canvas px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
              />
            </div>

            <div>
              <label class="block text-xs font-medium text-ink">{copy.phone}</label>
              <input
                id="checkout-phone"
                type="tel"
                required
                dir="ltr"
                value={customerPhone}
                onInput={(e) => setCustomerPhone((e.target as HTMLInputElement).value)}
                class="mt-1.5 w-full rounded-xl border border-rose/55 bg-canvas px-3.5 py-2.5 text-start text-sm text-ink focus:border-accent focus:outline-none"
              />
            </div>

            <div>
              <label class="block text-xs font-medium text-ink">{copy.email}</label>
              <input
                id="checkout-email"
                type="email"
                value={customerEmail}
                onInput={(e) => setCustomerEmail((e.target as HTMLInputElement).value)}
                class="mt-1.5 w-full rounded-xl border border-rose/55 bg-canvas px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
              />
            </div>

            <div>
              <label class="block text-xs font-medium text-ink">{copy.governorate}</label>
              <input
                id="checkout-governorate"
                type="text"
                required
                value={governorate}
                onInput={(e) => setGovernorate((e.target as HTMLInputElement).value)}
                class="mt-1.5 w-full rounded-xl border border-rose/55 bg-canvas px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
              />
            </div>
          </div>

          <div class="mt-4">
            <label class="block text-xs font-medium text-ink">{copy.address}</label>
            <textarea
              id="checkout-address"
              rows={2}
              required
              value={shippingAddress}
              onInput={(e) => setShippingAddress((e.target as HTMLTextAreaElement).value)}
              class="mt-1.5 w-full rounded-xl border border-rose/55 bg-canvas px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
            />
          </div>
        </div>

        <div class="rounded-3xl border border-rose/35 bg-surface/55 p-6 sm:p-8">
          <h2 class="font-serif text-2xl font-medium text-ink">
            {copy.paymentMethod}
          </h2>

          <div class="mt-4 space-y-3">
            {[
              { id: "DEPOSIT_50_PERCENT", label: copy.deposit50 },
              { id: "PAYMOB_CARD", label: copy.paymob },
              { id: "COD", label: copy.cod },
            ].map((opt) => (
              <label
                key={opt.id}
                class={`flex cursor-pointer items-center gap-3 rounded-2xl border p-4 text-sm transition ${
                  paymentMethod === opt.id
                    ? "border-accent bg-canvas font-medium text-ink"
                    : "border-rose/40 bg-canvas/60 text-muted"
                }`}
              >
                <input
                  type="radio"
                  name="payment_method"
                  value={opt.id}
                  checked={paymentMethod === opt.id}
                  onChange={() => setPaymentMethod(opt.id)}
                  class="accent-accent"
                />
                <span>{opt.label}</span>
              </label>
            ))}
          </div>

          <div class="mt-4">
            <label class="block text-xs font-medium text-ink">{copy.notes}</label>
            <input
              type="text"
              value={notes}
              onInput={(e) => setNotes((e.target as HTMLInputElement).value)}
              class="mt-1.5 w-full rounded-xl border border-rose/55 bg-canvas px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
            />
          </div>
        </div>

        <button
          id="checkout-submit-btn"
          type="submit"
          disabled={submitting}
          class="w-full rounded-full bg-accent px-8 py-4 text-sm font-medium text-white shadow-soft transition hover:bg-accent-hover disabled:opacity-60"
        >
          {submitting ? "..." : copy.placeOrder}
        </button>
      </form>

      {/* Summary Sidebar */}
      <aside class="lg:col-span-5">
        <div class="rounded-3xl border border-rose/35 bg-surface p-6 text-start sm:p-8">
          <h2 class="font-serif text-2xl font-medium text-ink">{copy.summary}</h2>
          <ul class="mt-5 space-y-4 border-b border-rose/30 pb-5">
            {cart.items.map((item) => (
              <li key={item.id} class="flex items-start justify-between gap-3 text-sm">
                <div>
                  <p class="font-medium text-ink">
                    {item.quantity} × {item.product_name}
                  </p>
                  <p class="text-xs text-muted">
                    {item.variant.color} · {item.variant.size}
                  </p>
                  {item.custom_name_text && (
                    <p class="mt-1 text-xs font-medium text-accent">
                      {cartCopy.personalizedPrefix} “{item.custom_name_text}”
                    </p>
                  )}
                </div>
                <span class="font-medium text-ink">
                  {formatEGP(item.line_total_egp, lang)}
                </span>
              </li>
            ))}
          </ul>

          <div class="mt-5 space-y-2 text-sm">
            <div class="flex justify-between text-muted">
              <span>{cartCopy.subtotal}</span>
              <span>{formatEGP(cart.subtotal_egp, lang)}</span>
            </div>
            <div class="flex justify-between pt-2 text-base font-semibold text-ink">
              <span>{copy.dueNow}</span>
              <span>{formatEGP(dueNow, lang)}</span>
            </div>
          </div>
        </div>
      </aside>
    </div>
  );
}
