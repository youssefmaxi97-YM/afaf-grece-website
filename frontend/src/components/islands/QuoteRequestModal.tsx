import { useEffect, useState } from "preact/hooks";
import { useStore } from "@nanostores/preact";
import { $quoteModal, closeQuoteModal } from "../../stores/ui";
import { UI_COPY, type Locale } from "../../i18n/ui";

interface Props {
  lang: Locale;
}

export default function QuoteRequestModal({ lang }: Props) {
  const modalState = useStore($quoteModal);
  const copy = UI_COPY[lang].quote;

  const [projectType, setProjectType] = useState<string>("DREAM_BEDROOM");
  const [clientName, setClientName] = useState<string>("");
  const [phone, setPhone] = useState<string>("");
  const [location, setLocation] = useState<string>("");
  const [dimensionsSqm, setDimensionsSqm] = useState<string>("");
  const [preferredTheme, setPreferredTheme] = useState<string>("");
  const [childName, setChildName] = useState<string>("");
  const [targetDate, setTargetDate] = useState<string>("");
  const [notes, setNotes] = useState<string>("");
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [submitted, setSubmitted] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string>("");

  useEffect(() => {
    if (modalState.open) {
      if (modalState.projectType) setProjectType(modalState.projectType);
      if (modalState.preferredTheme !== undefined) {
        setPreferredTheme(modalState.preferredTheme);
      }
      setSubmitted(false);
      setErrorMsg("");
    }
  }, [modalState.open, modalState.projectType, modalState.preferredTheme]);

  if (!modalState.open) return null;

  const projectLabel =
    copy.types[projectType as keyof typeof copy.types] || projectType;

  const whatsappSummary = [
    `Hello Afaf Grece Studio,`,
    `Project Type: ${projectLabel}`,
    clientName ? `Name: ${clientName}` : "",
    location ? `Location: ${location}` : "",
    dimensionsSqm ? `Area: ${dimensionsSqm} sqm` : "",
    preferredTheme ? `Theme / Package: ${preferredTheme}` : "",
    childName ? `Child's Name: ${childName}` : "",
    targetDate ? `Target Date: ${targetDate}` : "",
    notes ? `Notes: ${notes}` : "",
  ]
    .filter(Boolean)
    .join("\n");

  const whatsappHref = `https://wa.me/201003415551?text=${encodeURIComponent(
    whatsappSummary
  )}`;

  async function handleSubmit(e: Event) {
    e.preventDefault();
    const formEl = e.currentTarget as HTMLFormElement;
    const fd = new FormData(formEl);
    const resolvedPhone = (phone || String(fd.get("phone") || "")).trim();
    const resolvedLocation = (location || String(fd.get("location") || "")).trim();
    const resolvedName = (clientName || String(fd.get("client_name") || "")).trim();
    const resolvedTheme = (preferredTheme || String(fd.get("preferred_theme") || "")).trim();
    const resolvedChild = (childName || String(fd.get("child_name") || "")).trim();
    const resolvedDims = (dimensionsSqm || String(fd.get("dimensions_sqm") || "")).trim();
    const resolvedDate = (targetDate || String(fd.get("target_date") || "")).trim();
    const resolvedNotes = (notes || String(fd.get("notes") || "")).trim();
    const resolvedType = String(fd.get("project_type") || projectType || "DREAM_BEDROOM");

    setSubmitting(true);
    setErrorMsg("");
    try {
      const payload: Record<string, unknown> = {
        project_type: resolvedType,
        client_name: resolvedName,
        phone: resolvedPhone,
        location: resolvedLocation,
        preferred_theme: resolvedTheme,
        child_name: resolvedChild,
        notes: resolvedNotes,
      };
      if (resolvedDims) payload.dimensions_sqm = resolvedDims;
      if (resolvedDate) payload.target_date = resolvedDate;

      const res = await fetch("/api/v1/inquiries/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        const firstErr = Object.values(err).flat()[0];
        throw new Error(
          typeof firstErr === "string" ? firstErr : "Please verify your phone and location."
        );
      }
      setSubmitted(true);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Submission failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div
      id="quote-request-modal"
      class="fixed inset-0 z-50 flex items-center justify-center bg-ink/50 p-4 backdrop-blur-[2px]"
      role="dialog"
      aria-modal="true"
      aria-label={copy.title}
    >
      <div
        class="fixed inset-0"
        onClick={closeQuoteModal}
        aria-hidden="true"
      />

      <div class="relative z-10 max-h-[92vh] w-full max-w-xl overflow-y-auto rounded-3xl border border-rose/40 bg-canvas p-6 shadow-drawer sm:p-8">
        <div class="flex items-start justify-between gap-4">
          <div class="text-start">
            <h2 class="font-serif text-2xl font-semibold text-ink sm:text-3xl">
              {copy.title}
            </h2>
            <p class="mt-1.5 text-xs leading-relaxed text-muted sm:text-sm">
              {copy.subtitle}
            </p>
          </div>
          <button
            id="quote-modal-close"
            type="button"
            onClick={closeQuoteModal}
            class="rounded-full p-2 text-muted transition hover:bg-surface hover:text-ink"
            aria-label="Close modal"
          >
            ✕
          </button>
        </div>

        {submitted ? (
          <div
            id="quote-modal-success"
            class="mt-6 rounded-2xl border border-rose/45 bg-surface p-6 text-start"
          >
            <h3 class="font-serif text-2xl font-medium text-ink">
              {copy.successTitle}
            </h3>
            <p class="mt-2 text-sm leading-relaxed text-muted">
              {copy.successBody}
            </p>
            <div class="mt-5 flex flex-wrap gap-3">
              <a
                id="quote-whatsapp-link"
                href={whatsappHref}
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center justify-center rounded-full bg-[#25D366] px-5 py-2.5 text-xs font-semibold text-white transition hover:opacity-90 sm:text-sm"
              >
                {copy.whatsappCta}
              </a>
              <button
                type="button"
                onClick={closeQuoteModal}
                class="rounded-full border border-rose px-5 py-2.5 text-xs font-medium text-ink hover:bg-canvas sm:text-sm"
              >
                OK
              </button>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} class="mt-6 space-y-4 text-start">
            {errorMsg && (
              <p class="rounded-xl bg-blush/60 px-4 py-2.5 text-xs font-medium text-ink">
                {errorMsg}
              </p>
            )}

            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.projectType}
                </label>
                <select
                  id="quote-project-type"
                  name="project_type"
                  value={projectType}
                  onChange={(e) => setProjectType((e.target as HTMLSelectElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                >
                  <option value="DREAM_BEDROOM">{copy.types.DREAM_BEDROOM}</option>
                  <option value="GARDEN_PLAYHOUSE">{copy.types.GARDEN_PLAYHOUSE}</option>
                  <option value="COMMERCIAL_SPACE">{copy.types.COMMERCIAL_SPACE}</option>
                  <option value="BESPOKE_FURNITURE">{copy.types.BESPOKE_FURNITURE}</option>
                </select>
              </div>

              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.clientName}
                </label>
                <input
                  id="quote-client-name"
                  name="client_name"
                  type="text"
                  value={clientName}
                  onInput={(e) => setClientName((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>
            </div>

            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.phone}
                </label>
                <input
                  id="quote-phone"
                  name="phone"
                  type="tel"
                  required
                  dir="ltr"
                  placeholder="+20 100 000 0000"
                  value={phone}
                  onInput={(e) => setPhone((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-start text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>

              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.location}
                </label>
                <input
                  id="quote-location"
                  name="location"
                  type="text"
                  required
                  placeholder="Mivida, New Cairo"
                  value={location}
                  onInput={(e) => setLocation((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>
            </div>

            <div class="grid gap-4 sm:grid-cols-3">
              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.dimensions}
                </label>
                <input
                  id="quote-dimensions"
                  name="dimensions_sqm"
                  type="number"
                  step="0.5"
                  min="1"
                  value={dimensionsSqm}
                  onInput={(e) => setDimensionsSqm((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>

              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.preferredTheme}
                </label>
                <input
                  id="quote-theme"
                  name="preferred_theme"
                  type="text"
                  value={preferredTheme}
                  onInput={(e) => setPreferredTheme((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>

              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.childName}
                </label>
                <input
                  id="quote-child-name"
                  name="child_name"
                  type="text"
                  value={childName}
                  onInput={(e) => setChildName((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>
            </div>

            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.targetDate}
                </label>
                <input
                  id="quote-target-date"
                  name="target_date"
                  type="date"
                  value={targetDate}
                  onInput={(e) => setTargetDate((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>
              <div>
                <label class="block text-xs font-medium text-ink">
                  {copy.notes}
                </label>
                <input
                  id="quote-notes"
                  name="notes"
                  type="text"
                  value={notes}
                  onInput={(e) => setNotes((e.target as HTMLInputElement).value)}
                  class="mt-1.5 w-full rounded-xl border border-rose/55 bg-surface/65 px-3.5 py-2.5 text-sm text-ink focus:border-accent focus:outline-none"
                />
              </div>
            </div>

            <div class="flex flex-col gap-3 pt-2 sm:flex-row">
              <button
                id="quote-submit-btn"
                type="submit"
                disabled={submitting}
                class="flex-1 rounded-full bg-accent px-6 py-3 text-sm font-medium text-white transition hover:bg-accent-hover disabled:opacity-60"
              >
                {submitting ? "..." : copy.submitCta}
              </button>

              <a
                id="quote-whatsapp-direct-btn"
                href={whatsappHref}
                target="_blank"
                rel="noopener noreferrer"
                class="inline-flex items-center justify-center rounded-full border border-accent/70 bg-surface px-5 py-3 text-xs font-semibold text-ink transition hover:bg-blush/50 sm:text-sm"
              >
                {copy.whatsappCta}
              </a>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
