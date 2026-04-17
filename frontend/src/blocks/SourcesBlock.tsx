import { useState } from "react";

type Source = {
  source: string;
  page: string | null;
};

type Props = {
  items: Source[];
};

// Helper function to check if a string is a URL
function isUrl(str: string): boolean {
  try {
    new URL(str);
    return true;
  } catch {
    return false;
  }
}

export function SourcesBlock({ items }: Props) {
  const [open, setOpen] = useState(false);

  if (!items || items.length === 0) return null;

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden bg-white">
      <button
        onClick={() => setOpen(!open)}
        className="w-full px-3 py-2 text-left font-medium bg-gray-50 hover:bg-gray-100 text-gray-900 transition-colors flex items-center justify-between group"
      >
        <div className="flex items-center gap-2">
          <span className="text-sm">📚 Sources ({items.length})</span>
        </div>
        <svg 
          className={`w-4 h-4 text-gray-600 transition-transform duration-200 ${open ? 'rotate-180' : ''}`} 
          fill="none" 
          stroke="currentColor" 
          viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      {open && (
        <div className="px-3 py-2 bg-white border-t border-gray-200">
          <ul className="space-y-1.5">
            {items.map((s) => {
              const sourceIsUrl = isUrl(s.source);
              
              return (
                <li key={`${s.source}-${s.page}`} className="flex items-start gap-2 text-xs text-gray-700">
                  <span className="flex-shrink-0 text-gray-400 mt-0.5">•</span>
                  <div className="flex-1 pt-0 min-w-0">
                    {sourceIsUrl ? (
                      <a
                        href={s.source}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:underline inline-flex items-center gap-1 break-all font-medium"
                      >
                        {s.source}
                        <svg className="w-3 h-3 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                        </svg>
                      </a>
                    ) : (
                      <span className="text-gray-700 font-medium">{s.source}</span>
                    )}
                    {s.page && (
                      <span className="text-gray-600 ml-1 text-xs font-medium">
                        (page {s.page})
                      </span>
                    )}
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      )}
    </div>
  );
}
