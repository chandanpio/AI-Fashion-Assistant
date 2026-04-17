/**
 * 📝 TextBlock - Simple, clean text rendering
 * Production-grade with error handling
 */

interface TextBlockProps {
  text: string;
  variant?: "normal" | "compact" | "emphasized";
}

export function TextBlock({ text, variant = "normal" }: TextBlockProps) {
  // Defensive checks
  if (!text) {
    return (
      <div className="p-4 bg-gray-100/50 rounded-lg text-gray-500 italic text-sm">
        (No text content)
      </div>
    );
  }

  if (typeof text !== "string") {
    console.warn("TextBlock: Expected string, got", typeof text);
    return (
      <div className="p-4 bg-yellow-50 rounded-lg text-yellow-700 text-sm border border-yellow-200">
        ⚠️ Invalid text format
      </div>
    );
  }

  // Split into paragraphs and filter empty ones
  const paragraphs = text.split("\n\n").filter((p) => p && p.trim().length > 0);

  if (paragraphs.length === 0) {
    return (
      <div className="p-4 bg-gray-100/50 rounded-lg text-gray-500 italic text-sm">
        (Empty content)
      </div>
    );
  }

  return (
    <div className={`space-y-4 text-gray-900 ${variant === "compact" ? "text-sm space-y-2" : ""}`}>
      {paragraphs.map((para, idx) => (
        <p
          key={idx}
          className={`leading-7 whitespace-pre-wrap break-words ${
            variant === "compact" ? "text-sm leading-6" : "text-base"
          } ${variant === "emphasized" ? "font-semibold text-gray-950" : "font-normal text-gray-800"}`}
        >
          {para.trim()}
        </p>
      ))}
    </div>
  );
}

export type { TextBlockProps };
