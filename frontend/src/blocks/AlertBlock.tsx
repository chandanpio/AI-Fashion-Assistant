import React from "react";

type Props = {
  message: string;
  type?: "info" | "warning" | "error" | "success";
  icon?: string;
  dismissible?: boolean;
};

export function AlertBlock({ message, type = "info", icon, dismissible = true }: Props) {
  const [dismissed, setDismissed] = React.useState(false);

  const typeStyles = {
    info: "bg-blue-50 border-l-4 border-blue-500 text-blue-950",
    warning: "bg-yellow-50 border-l-4 border-yellow-500 text-yellow-950",
    error: "bg-red-50 border-l-4 border-red-500 text-red-950",
    success: "bg-green-50 border-l-4 border-green-500 text-green-950",
  };

  const typeIcons = {
    info: "ℹ️",
    warning: "⚠️",
    error: "❌",
    success: "✅",
  };

  if (dismissed && dismissible) return null;

  return (
    <div className={`${typeStyles[type]} p-4 rounded-lg flex gap-3 items-start`}>
      <span className="text-lg flex-shrink-0 mt-0.5">{icon || typeIcons[type]}</span>
      
      <div className="flex-1">
        <p className="font-normal text-gray-800">{message}</p>
      </div>

      {dismissible && (
        <button
          onClick={() => setDismissed(true)}
          className="flex-shrink-0 text-lg hover:opacity-60 transition-opacity mt-0.5"
        >
          ✕
        </button>
      )}
    </div>
  );
}
