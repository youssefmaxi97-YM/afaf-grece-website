import { useState } from "preact/hooks";
import type { GalleryPhotoDTO } from "../../lib/api";

interface Props {
  photos: GalleryPhotoDTO[];
}

export default function LightboxGallery({ photos }: Props) {
  const [activeIdx, setActiveIdx] = useState<number | null>(null);

  if (!photos || photos.length === 0) return null;

  const activePhoto = activeIdx !== null ? photos[activeIdx] : null;

  return (
    <div>
      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {photos.map((photo, idx) => {
          const thumbUrl =
            photo.image?.thumb_webp_url || photo.image?.webp_url || photo.image?.url || "";
          if (!thumbUrl) return null;
          return (
            <button
              key={photo.id || idx}
              type="button"
              onClick={() => setActiveIdx(idx)}
              class="group overflow-hidden rounded-2xl border border-rose/30 bg-surface text-start transition hover:shadow-soft"
            >
              <div class="aspect-[4/3] overflow-hidden">
                <img
                  src={thumbUrl}
                  alt={photo.caption || photo.image?.alt || "Afaf Grece Gallery"}
                  loading="lazy"
                  class="h-full w-full object-cover transition duration-500 group-hover:scale-105"
                />
              </div>
              {photo.caption && (
                <p class="p-3.5 text-xs leading-relaxed text-muted">{photo.caption}</p>
              )}
            </button>
          );
        })}
      </div>

      {activePhoto && (
        <div
          class="fixed inset-0 z-50 flex items-center justify-center bg-ink/85 p-4 backdrop-blur-sm"
          role="dialog"
          aria-modal="true"
          onClick={() => setActiveIdx(null)}
        >
          <div
            class="relative max-w-4xl overflow-hidden rounded-3xl bg-canvas p-3 shadow-drawer sm:p-5"
            onClick={(e) => e.stopPropagation()}
          >
            <img
              src={activePhoto.image?.webp_url || activePhoto.image?.url || ""}
              alt={activePhoto.caption || "Afaf Grece Project"}
              class="max-h-[76vh] w-full rounded-2xl object-contain"
            />
            <div class="mt-3 flex items-center justify-between gap-4 px-2">
              <p class="text-start text-xs text-muted sm:text-sm">
                {activePhoto.caption}
              </p>
              <button
                type="button"
                onClick={() => setActiveIdx(null)}
                class="rounded-full bg-surface px-4 py-1.5 text-xs font-medium text-ink hover:bg-blush/50"
              >
                ✕
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
