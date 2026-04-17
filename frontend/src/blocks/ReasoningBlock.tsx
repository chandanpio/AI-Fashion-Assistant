import { useState } from "react";
import { ChevronDown } from "lucide-react";

type Props = {
  steps: string[];
};

export function ReasoningBlock({ steps }: Props) {
  const [open, setOpen] = useState(true);

  if (!steps || steps.length === 0) return null;

  return (
    <div className="rounded-lg overflow-hidden border border-gray-200 bg-gray-50">
      <button
        onClick={() => setOpen(!open)}
        className="w-full px-3 py-2 text-left font-medium bg-gray-50 hover:bg-gray-100 text-gray-900 transition-colors flex items-center justify-between group"
      >
        <div className="flex items-center gap-2">
          <span className="text-base">🧠</span>
          <span className="text-xs font-medium">Reasoning Process</span>
        </div>
        <ChevronDown size={16} className={`transition-transform duration-200 text-gray-600 ${open ? 'rotate-180' : ''}`} />
      </button>

      {open && (
        <div className="px-3 py-2 bg-white border-t border-gray-200 space-y-1 max-h-60 overflow-y-auto">
          <ol className="space-y-1.5">
            {steps.map((step, i) => (
              <li key={step} className="flex gap-2 text-xs text-gray-700">
                <span className="flex-shrink-0 w-5 h-5 rounded-full bg-gray-300 text-white flex items-center justify-center font-semibold text-xs leading-none">
                  {i + 1}
                </span>
                <span className="pt-0.5 leading-snug">{step}</span>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
