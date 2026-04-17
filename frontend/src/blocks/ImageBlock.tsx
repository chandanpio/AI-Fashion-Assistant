import { useState } from "react";

type Props = {
  src: string;
  alt: string;
  caption?: string;
  width?: number;
  height?: number;
  zoom?: boolean;
};

export function ImageBlock({ src, alt, caption, width, height, zoom = true }: Props) {
  const [isZoomed, setIsZoomed] = useState(false);

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative max-w-2xl w-full">
        <img
          src={src}
          alt={alt}
          width={width}
          height={height}
          className={`w-full rounded-lg shadow-lg ${zoom ? "cursor-zoom-in hover:opacity-90" : ""}`}
          onClick={() => {
            if (zoom) setIsZoomed(true);
          }}
        />
      </div>
      {caption && (
        <p className="text-sm text-gray-600 dark:text-gray-400 text-center max-w-2xl">
          {caption}
        </p>
      )}

      {/* Zoom Modal */}
      {isZoomed && zoom && (
        <div
          className="fixed inset-0 bg-black bg-opacity-75 z-50 flex items-center justify-center cursor-zoom-out"
          onClick={() => setIsZoomed(false)}
        >
          <img
            src={src}
            alt={alt}
            className="max-w-4xl max-h-screen object-contain rounded-lg"
          />
        </div>
      )}
    </div>
  );
}
