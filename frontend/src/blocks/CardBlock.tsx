type Props = {
  title: string;
  content: string;
  metadata?: Record<string, string>;
  icon?: string;
  link?: string;
};

export function CardBlock({ title, content, metadata, icon, link }: Props) {
  return (
    <div
      className={`p-4 rounded-lg border border-gray-200 dark:border-gray-700 hover:shadow-lg transition-shadow ${
        link ? "cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-800" : ""
      }`}
      onClick={() => {
        if (link) window.open(link, "_blank");
      }}
    >
      <div className="flex items-start gap-3">
        {icon && <span className="text-2xl">{icon}</span>}
        <div className="flex-1">
          <h3 className="font-bold text-lg mb-2 text-gray-900">{title}</h3>
          <p className="text-gray-800 text-sm mb-3 font-normal leading-relaxed">{content}</p>
          
          {metadata && Object.keys(metadata).length > 0 && (
            <div className="flex flex-wrap gap-2">
              {Object.entries(metadata).map(([key, value]) => (
                <span
                  key={key}
                  className="px-2 py-1 text-xs bg-gray-200 rounded font-normal text-gray-900"
                >
                  <span className="font-semibold">{key}:</span> {value}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
