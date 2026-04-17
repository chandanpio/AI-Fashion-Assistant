import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { SourceInfo } from "../types/response";

interface CardRendererProps {
  content: string;
  sources?: SourceInfo[];
}

interface Card {
  title: string;
  description: string;
}

/**
 * 🎴 Card View Renderer
 * 
 * Parses markdown content and renders as card components
 * Example input:
 *   ## Class
 *   A blueprint that groups data (attributes) and behavior (methods)...
 *   - Feature 1: ...
 *   - Feature 2: ...
 *
 *   ## Method
 *   A function defined inside a class...
 */
export function CardRenderer({ content, sources }: CardRendererProps) {
  const cards = parseCardsFromMarkdown(content);

  if (cards.length === 0) {
    return <div className="text-gray-500 italic">Unable to parse content as cards</div>;
  }

  return (
    <div className="space-y-4">
      {/* Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {cards.map((card, idx) => (
          <CardComponent key={idx} card={card} />
        ))}
      </div>

      {/* Sources */}
      {sources && sources.length > 0 && (
        <div className="mt-6 pt-4 border-t border-gray-200">
          <h3 className="font-semibold text-sm text-gray-900 mb-2">📚 Sources</h3>
          <div className="space-y-1.5">
            {sources.map((source, idx) => (
              <div key={idx} className="p-2 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                <p className="text-xs text-gray-600">{source.source}</p>
                {source.page && <p className="text-xs text-gray-500">Page {source.page}</p>}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

interface CardComponentProps {
  card: Card;
}

function CardComponent({ card }: CardComponentProps) {
  return (
    <div className="p-5 rounded-xl border border-gray-200 bg-white hover:shadow-lg hover:border-blue-300 transition-all duration-200">
      {/* Card Title */}
      <h3 className="font-bold text-lg mb-3 text-gray-900 flex items-center gap-2">
        <span className="text-xl">🎴</span>
        {card.title}
      </h3>

      {/* Card Description - render markdown */}
      <div className="text-gray-700 text-sm space-y-2 prose prose-sm max-w-none">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{
            p: ({ children }) => <p className="text-gray-700 text-sm">{children}</p>,
            ul: ({ children }) => (
              <ul className="list-disc list-inside space-y-1 ml-2">{children}</ul>
            ),
            li: ({ children }) => <li className="text-gray-700 text-sm">{children}</li>,
            strong: ({ children }) => <strong className="font-semibold text-gray-900">{children}</strong>,
            code: ({ children }) => (
              <code className="bg-gray-100 px-2 py-1 rounded text-xs font-mono text-red-600">
                {children}
              </code>
            ),
          }}
        >
          {card.description}
        </ReactMarkdown>
      </div>
    </div>
  );
}

/**
 * Parse markdown content into card array
 * Looks for ## headings as card titles
 * Everything after heading until next heading is description
 */
function parseCardsFromMarkdown(content: string): Card[] {
  const cards: Card[] = [];

  // Split by markdown level 2 headings (##)
  const sections = content.split(/^##\s+/m).filter((s) => s.trim());

  for (const section of sections) {
    const lines = section.split("\n");
    if (lines.length === 0) continue;

    // First line is title
    const title = lines[0].trim();

    // Rest is description (until next ## heading if any)
    const descriptionLines = lines
      .slice(1)
      .join("\n")
      .trim()
      // Remove ### headings (they'll be in description)
      .split(/^###/)
      .map((part) => part.trim())
      .filter((part) => part.length > 0);

    const description = descriptionLines.join("\n\n").trim();

    if (title) {
      cards.push({
        title,
        description: description || title, // Fallback to title if no description
      });
    }
  }

  return cards;
}
