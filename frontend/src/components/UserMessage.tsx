import { useState } from "react";
import type { Message } from "../types/message";

type Props = {
  message: Message;
};

/**
 * UserMessage - Premium styled user message bubble
 * Right-aligned with luxury dark gradient background
 * Clean and modern with minimal styling
 */
export function UserMessage({ message }: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="message-user relative group/message">
      {/* Message content */}
      <div className="message-content">
        <p className="whitespace-pre-wrap break-words">{message.content}</p>
      </div>

      {/* Copy button - visible on hover */}
      <button
        onClick={handleCopy}
        className="message-copy-btn absolute top-2 right-2 bg-white/10 hover:bg-white/20 border-0"
        title={copied ? "Copied!" : "Copy message"}
        aria-label="Copy message"
      >
        {copied ? (
          <svg className="w-4 h-4 text-green-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        ) : (
          <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
          </svg>
        )}
      </button>

      {/* Timestamp - shows on hover on desktop */}
      {message.timestamp && (
        <div className="text-xs text-white/60 mt-1.5 opacity-0 group-hover/message:opacity-100 transition-opacity">
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      )}
    </div>
  );
}
