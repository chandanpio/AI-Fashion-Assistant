type Source = {
  title: string;
  url: string;
  snippet?: string;
  relevance_score?: number;
};

type Props = {
  sources: Source[];
};

export function SourcesDetailedBlock({ sources }: Props) {
  return (
    <div className="flex flex-col gap-2">
      <h3 className="font-semibold text-sm text-gray-900">📚 Sources</h3>
      
      <div className="space-y-1.5">
        {sources.map((source) => (
          <div
            key={source.url}
            className="p-2 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="font-medium text-blue-600 hover:underline block text-xs"
            >
              {source.title}
            </a>
            
            <p className="text-xs text-gray-600 mt-0.5 truncate">
              {source.url}
            </p>

            {source.snippet && (
              <p className="text-xs text-gray-700 mt-1 line-clamp-2 italic">
                "{source.snippet}"
              </p>
            )}

            {source.relevance_score !== undefined && (
              <div className="mt-1.5 flex items-center gap-2">
                <span className="text-xs font-medium text-gray-700 flex-shrink-0">
                  Relevance:
                </span>
                <div className="w-12 h-1.5 bg-gray-200 rounded-full overflow-hidden flex-shrink-0">
                  <div
                    className="h-full bg-green-500"
                    style={{ width: `${Math.round(source.relevance_score * 100)}%` }}
                  />
                </div>
                <span className="text-xs font-medium text-gray-700 flex-shrink-0">
                  {Math.round(source.relevance_score * 100)}%
                </span>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
