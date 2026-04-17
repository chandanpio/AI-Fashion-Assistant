type Props = {
  score: number;
};

export function ConfidenceBlock({ score }: Props) {
  const percent = Math.round(score * 100);

  const color = score > 0.75 ? "bg-green-500" : score > 0.5 ? "bg-amber-500" : "bg-red-500";
  const colorLabel = score > 0.75 ? "Highly Confident" : score > 0.5 ? "Moderate Confidence" : "Low Confidence";

  return (
    <div className="rounded-lg bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-900/50 dark:to-slate-800/50 border border-slate-200 dark:border-slate-700 p-4 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <span className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
          <span>✓</span>
          <span>Answer Confidence</span>
        </span>
        <span className="text-lg font-bold text-gray-900 dark:text-white">{percent}%</span>
      </div>
      <div className="w-full h-2.5 rounded-full bg-gray-300 dark:bg-gray-600 overflow-hidden shadow-inner">
        <div
          className={`h-full rounded-full ${color} transition-all duration-500 shadow-lg`}
          style={{ width: `${percent}%` }}
        />
      </div>
      <div className="text-xs text-gray-600 dark:text-gray-400 mt-2 font-medium">{colorLabel}</div>
    </div>
  );
}
