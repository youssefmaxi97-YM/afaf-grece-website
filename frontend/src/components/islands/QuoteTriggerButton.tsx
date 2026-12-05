import { openQuoteModal, type QuoteModalContext } from "../../stores/ui";

interface Props {
  label: string;
  projectType?: QuoteModalContext["projectType"];
  preferredTheme?: string;
  variant?: "primary" | "outline";
  id?: string;
}

export default function QuoteTriggerButton({
  label,
  projectType = "DREAM_BEDROOM",
  preferredTheme = "",
  variant = "primary",
  id,
}: Props) {
  const baseClass =
    variant === "outline"
      ? "inline-flex items-center justify-center gap-2 rounded-full border border-accent/65 px-4 py-1.5 text-xs font-medium text-accent transition hover:bg-accent hover:text-white sm:text-sm"
      : "inline-flex items-center justify-center gap-2 rounded-full bg-accent px-6 py-3 text-sm font-medium text-white shadow-soft transition hover:bg-accent-hover";

  return (
    <button
      id={id}
      type="button"
      onClick={() => openQuoteModal(projectType, preferredTheme)}
      class={baseClass}
    >
      <span>{label}</span>
    </button>
  );
}
