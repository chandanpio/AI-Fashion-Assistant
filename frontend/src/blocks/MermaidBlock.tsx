import { useEffect, useRef, useState } from "react";

type Props = {
  code: string;
  title?: string;
};

export function MermaidBlock({ code, title }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!containerRef.current) return;

    const renderDiagram = async () => {
      try {
        setError(null);
        setIsLoading(true);

        // Dynamically import mermaid
        const mermaid = (await import("mermaid")).default;
        
        // Initialize mermaid with default config
        mermaid.initialize({ startOnLoad: true, theme: "default" });

        // Create unique ID for this diagram
        const diagramId = `mermaid-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
        
        // Render the diagram
        const { svg } = await mermaid.render(diagramId, code);
        
        if (containerRef.current) {
          containerRef.current.innerHTML = svg;
        }
        
        setIsLoading(false);
      } catch (err) {
        setError(
          err instanceof Error
            ? `Failed to render diagram: ${err.message}`
            : "Failed to render diagram"
        );
        setIsLoading(false);
        console.error("Mermaid rendering error:", err);
      }
    };

    renderDiagram();
  }, [code]);

  if (error) {
    return (
      <div className="my-4 p-4 bg-red-50 border border-red-200 rounded-lg">
        <p className="text-red-600 font-semibold">❌ Diagram Error</p>
        <p className="text-red-500 text-sm mt-1">{error}</p>
        <details className="mt-2">
          <summary className="text-xs text-red-500 cursor-pointer">Show code</summary>
          <pre className="text-xs bg-red-100 p-2 mt-1 rounded overflow-x-auto">
            {code}
          </pre>
        </details>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="my-4 p-4 bg-gray-100 border border-gray-200 rounded-lg animate-pulse">
        <div className="h-32 bg-gray-300 rounded"></div>
      </div>
    );
  }

  return (
    <div className="my-4 p-4 bg-gradient-to-br from-gray-50 to-gray-100 rounded-lg border border-gray-200 shadow-sm">
      {title && <p className="font-semibold text-gray-700 mb-3">📊 {title}</p>}
      <div
        ref={containerRef}
        className="flex justify-center overflow-x-auto [&_svg]:max-w-full [&_svg]:h-auto"
      />
    </div>
  );
}
