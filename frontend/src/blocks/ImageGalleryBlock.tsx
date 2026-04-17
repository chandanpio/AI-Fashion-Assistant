import { useState } from "react";

type Props = {
  images: Array<{ src: string; alt: string; caption?: string }>;
  layout?: "grid" | "carousel";
  columns?: number;
};

export function ImageGalleryBlock({ images, layout = "grid", columns = 3 }: Props) {
  const [carouselIndex, setCarouselIndex] = useState(0);

  if (layout === "carousel" && images.length > 0) {
    const current = images[carouselIndex];
    return (
      <div className="flex flex-col items-center gap-4">
        <div className="max-w-4xl w-full">
          <img
            src={current.src}
            alt={current.alt}
            className="w-full rounded-lg shadow-lg"
          />
        </div>
        {current.caption && (
          <p className="text-sm font-medium text-gray-950">{current.caption}</p>
        )}
        <div className="flex gap-2">
          <button
            onClick={() => setCarouselIndex((i) => (i - 1 + images.length) % images.length)}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            ← Previous
          </button>
          <span className="px-4 py-2 text-sm font-medium text-gray-950">
            {carouselIndex + 1} / {images.length}
          </span>
          <button
            onClick={() => setCarouselIndex((i) => (i + 1) % images.length)}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            Next →
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className={`grid gap-4 grid-cols-${columns}`}>
      {images.map((img) => (
        <div key={img.src} className="flex flex-col gap-2">
          <img src={img.src} alt={img.alt} className="w-full rounded-lg shadow" />
          {img.caption && (
            <p className="text-xs font-medium text-gray-950 text-center">
              {img.caption}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}
