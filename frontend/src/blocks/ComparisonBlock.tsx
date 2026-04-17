type ComparisonItem = {
  label: string;
  left_value: string;
  right_value: string;
};

type Props = {
  left_title: string;
  right_title: string;
  items: ComparisonItem[];
  left_color?: string;
  right_color?: string;
};

export function ComparisonBlock({
  left_title,
  right_title,
  items,
  left_color = "blue",
  right_color = "green",
}: Props) {
  const colorMap: Record<string, string> = {
    blue: "bg-blue-50 border-blue-200",
    green: "bg-green-50 border-green-200",
    red: "bg-red-50 border-red-200",
    purple: "bg-purple-50 border-purple-200",
  };

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden shadow-sm my-4">
      <div className="grid grid-cols-2 gap-0 border-b-2 border-gray-200">
        <div className={`${colorMap[left_color]} p-4 font-semibold text-gray-800 border-r border-gray-200`}>
          {left_title}
        </div>
        <div className={`${colorMap[right_color]} p-4 font-semibold text-gray-800`}>{right_title}</div>
      </div>

      <div className="bg-white">
        {items.map((item, idx) => (
          <div
            key={item.label}
            className={`grid grid-cols-2 gap-0 border-t border-gray-200 transition-colors ${
              idx % 2 === 0 ? "bg-white hover:bg-gray-50" : "bg-gray-50/50 hover:bg-gray-100"
            }`}
          >
            <div className="p-4 border-r border-gray-200">
              <div className="text-sm font-semibold text-gray-700 mb-1">{item.label}</div>
              <div className="text-sm text-gray-800">{item.left_value}</div>
            </div>
            <div className="p-4">
              <div className="text-sm font-semibold text-gray-700 mb-1">{item.label}</div>
              <div className="text-sm text-gray-800">{item.right_value}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
