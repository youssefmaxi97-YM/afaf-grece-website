import { atom } from "nanostores";

export interface QuoteModalContext {
  open: boolean;
  projectType?: "DREAM_BEDROOM" | "GARDEN_PLAYHOUSE" | "COMMERCIAL_SPACE" | "BESPOKE_FURNITURE";
  preferredTheme?: string;
}

export const $cartOpen = atom<boolean>(false);

export const $quoteModal = atom<QuoteModalContext>({
  open: false,
  projectType: "DREAM_BEDROOM",
  preferredTheme: "",
});

export function openQuoteModal(
  projectType: QuoteModalContext["projectType"] = "DREAM_BEDROOM",
  preferredTheme = ""
) {
  $quoteModal.set({ open: true, projectType, preferredTheme });
}

export function closeQuoteModal() {
  $quoteModal.set({ ...$quoteModal.get(), open: false });
}
