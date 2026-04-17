type Props = {
  text: string;
  author?: string;
  source?: string;
  style?: "primary" | "secondary" | "accent";
};

export function QuoteBlock({ text, author, source, style = "primary" }: Props) {
  const styleMap = {
    primary: "border-l-4 border-blue-500 bg-blue-50 dark:bg-blue-900/20",
    secondary: "border-l-4 border-gray-400 bg-gray-50 dark:bg-gray-900/20",
    accent: "border-l-4 border-purple-500 bg-purple-50 dark:bg-purple-900/20",
  };

  return (
    <div className={`${styleMap[style]} p-4 rounded-lg border-l-4`}>
      <p className="text-lg italic font-normal text-gray-900 mb-3 leading-relaxed">
        "{text}"
      </p>
      
      <div className="flex items-center justify-between gap-2">
        {author && (
          <p className="text-sm font-normal text-gray-700">
            — {author}
          </p>
        )}
        {source && (
          <p className="text-xs font-normal text-gray-600 text-right">{source}</p>
        )}
      </div>
    </div>
  );
}
