import { useState } from "react";
import { Send, Paperclip } from "lucide-react";

type Props = {
  onSend: (query: string) => void;
  disabled?: boolean;
};

export function ChatInput({ onSend, disabled }: Props) {
  const [value, setValue] = useState("");

  function handleSubmit() {
    if (!value.trim()) return;
    onSend(value.trim());
    setValue("");
  }

  return (
    <div className="w-full">
      <div className="space-y-1 sm:space-y-2">
        {/* Enhanced input with fashion design tokens and 44px touch targets */}
        <div 
          className="flex items-end gap-2 sm:gap-3 rounded-xl px-3 sm:px-4 py-2 sm:py-3 shadow-lg hover:shadow-xl transition-all focus-within:ring-2 focus-within:ring-offset-2"
          style={{
            background: 'var(--color-bg-surface)',
            border: '1px solid var(--color-border-light)',
            '--tw-ring-color': 'var(--color-accent)',
            transition: 'var(--transition-base)'
          } as React.CSSProperties}
        >
          {/* File attachment button - 44px minimum tap target */}
          <button
            type="button"
            disabled={disabled}
            className="rounded-lg transition-all flex-shrink-0 hover:scale-105 active:scale-95"
            style={{
              minWidth: '44px',
              minHeight: '44px',
              padding: 'var(--space-2)',
              color: 'var(--color-text-secondary)',
            }}
            title="Attach file"
          >
            <Paperclip size={20} strokeWidth={1.5} />
          </button>

          {/* Main input field with design system typography */}
          <input
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSubmit();
              }
            }}
            disabled={disabled}
            placeholder="Ask me anything about fashion..."
            className="flex-1 bg-transparent focus:outline-none disabled:opacity-50 min-w-0"
            style={{
              fontSize: 'var(--text-base)',
              color: 'var(--color-text-primary)',
              fontFamily: 'var(--font-body)',
              minHeight: '44px',
              padding: 'var(--space-2) 0'
            }}
          />

          {/* Send button - 44px minimum tap target with accent gradient */}
          <button
            onClick={handleSubmit}
            disabled={disabled || !value.trim()}
            className="rounded-lg transition-all transform hover:scale-105 active:scale-95 shadow-md hover:shadow-lg disabled:shadow-none disabled:cursor-not-allowed flex-shrink-0"
            style={{
              minWidth: '44px',
              minHeight: '44px',
              padding: 'var(--space-3)',
              background: disabled || !value.trim() ? 'var(--color-border-medium)' : 'var(--gradient-accent)',
              color: 'var(--color-text-inverse)',
              transition: 'var(--transition-base)'
            }}
            title="Send message (or press Enter)"
          >
            <Send size={20} strokeWidth={2.5} />
          </button>
        </div>

        {/* Enhanced footer hint */}
        <div 
          className="text-xs text-center font-medium opacity-60 hover:opacity-100 transition-opacity hidden sm:block"
          style={{ 
            color: 'var(--color-text-muted)',
            fontFamily: 'var(--font-body)'
          }}
        >
          💡 Shift + Enter for new line • Enter to send
        </div>
      </div>
    </div>
  );
}
