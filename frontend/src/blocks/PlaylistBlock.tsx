type PlaylistItem = {
  title: string;
  url: string;
  description?: string;
  icon?: string;
};

type Props = {
  items: PlaylistItem[];
  title?: string;
};

export function PlaylistBlock({ items, title }: Props) {
  return (
    <div className="flex flex-col gap-3">
      {title && <h3 className="text-lg font-semibold text-gray-950">{title}</h3>}
      
      <div className="space-y-2">
        {items.map((item) => (
          <a
            key={item.url}
            href={item.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-start gap-3 p-3 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors"
          >
            {item.icon && <span className="text-xl flex-shrink-0 pt-1">{item.icon}</span>}
            <div className="flex-1 min-w-0">
              <p className="font-semibold text-blue-600 dark:text-blue-400 break-words">
                {item.title}
              </p>
              {item.description && (
                <p className="text-sm font-medium text-gray-900 mt-1">{item.description}</p>
              )}
              <p className="text-xs font-medium text-gray-800 mt-1 break-all">{item.url}</p>
            </div>
            <span className="text-lg flex-shrink-0">↗</span>
          </a>
        ))}
      </div>
    </div>
  );
}
