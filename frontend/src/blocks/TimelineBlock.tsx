type TimelineItem = {
  step: number;
  title: string;
  description: string;
  status?: "pending" | "in-progress" | "completed";
};

type Props = {
  items: TimelineItem[];
  direction?: "vertical" | "horizontal";
};

export function TimelineBlock({ items, direction = "vertical" }: Props) {
  const getStatusColor = (status?: string) => {
    switch (status) {
      case "completed":
        return "bg-green-500";
      case "in-progress":
        return "bg-blue-500";
      default:
        return "bg-gray-300";
    }
  };

  return (
    <div className={`flex ${direction === "horizontal" ? "overflow-x-auto gap-4" : "flex-col gap-6"}`}>
      {items.map((item, idx) => (
        <div key={item.step} className={`flex ${direction === "horizontal" ? "flex-col min-w-max" : "flex-row gap-4"}`}>
          <div className="flex flex-col items-center">
            <div className={`w-10 h-10 rounded-full ${getStatusColor(item.status)} flex items-center justify-center text-white font-bold`}>
              {item.step}
            </div>
            {idx < items.length - 1 && (
              <div className={`${direction === "horizontal" ? "w-0.5 h-12" : "w-0.5 h-16"} bg-gray-300 dark:bg-gray-600`} />
            )}
          </div>

          <div className="pt-1 pb-8">
            <h4 className="font-semibold text-base text-gray-950">{item.title}</h4>
            <p className="font-medium text-gray-900 text-sm mt-1">{item.description}</p>
            {item.status && (
              <span className="text-xs mt-2 inline-block px-2 py-1 bg-gray-200 text-gray-950 font-medium rounded-full">
                {item.status}
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
