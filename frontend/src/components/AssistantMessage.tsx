import { useState } from "react";
import { BlockRenderer } from "../blocks/BlockRenderer";
import { ReasoningBlock } from "../blocks/ReasoningBlock";
import { ResponseRenderer } from "./ResponseRenderer";
import type { Message } from "../types/message";

type Props = {
  message: Message;
  isFirstInGroup: boolean;
};

/**
 * AssistantMessage - Unified component for all assistant messages
 * Handles:
 * - Simple text responses
 * - Complex blocks (weather, tables, etc.)
 * - New response format (detected_intent)
 * - Streaming state
 */
export function AssistantMessage({ message, isFirstInGroup }: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const textToCopy = getMessageText();
    await navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getMessageText = () => {
    // Extract text from blocks
    if (message.blocks && message.blocks.length > 0) {
      return message.blocks
        .map(block => {
          if (block.type === 'text') return block.text;
          if (block.type === 'sources') return block.items?.map(item => item.source).join('\n') || '';
          if (block.type === 'reasoning') return block.steps?.join('\n') || '';
          return '';
        })
        .filter(Boolean)
        .join('\n\n');
    }
    return message.content || '';
  };

  const hasBlocks = message.blocks && message.blocks.length > 0;
  const hasNewResponseFormat = message.detected_intent;

  return (
    <div className="flex flex-col gap-2 w-full group">
      {/* Show name and timestamp only on first message in group */}
      {isFirstInGroup && (
        <div className="message-header">
          <span className="font-semibold text-slate-700">AI Assistant</span>
          <span className="text-xs px-2 py-0.5 rounded-full bg-green-100/60 text-green-700 font-medium">●</span>
          {message.timestamp && (
            <span className="text-xs text-slate-400">
              {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          )}
        </div>
      )}

      {/* Streaming indicator - Subtle, minimal */}
      {message.isStreaming && message.status && message.status.length > 0 && (
        <div className="message-streaming px-1">
          {message.status[0] || "Processing..."}
        </div>
      )}

      {/* Message content - Unified surface for all types */}
      <div className="message-assistant relative group/message">
        <div className="message-content">
          {/* New response format */}
          {hasNewResponseFormat ? (
            <ResponseRenderer
              answer={message.content}
              detected_intent={message.detected_intent}
              data_type={message.data_type}
              _weather_data={message._weather_data}
              _forecast_days={message._forecast_days}
              sources={message.sources}
            />
          ) : /* Legacy blocks */ hasBlocks ? (
            <BlockRenderer blocks={message.blocks || []} />
          ) : (
            /* Simple text message */
            <p className="whitespace-pre-wrap">{message.content}</p>
          )}
        </div>

        {/* Reasoning/Trace Block - Shows planning steps if available */}
        {message.trace && message.trace.length > 0 && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <ReasoningBlock steps={message.trace} />
          </div>
        )}

        {/* Copy button - visible on hover/focus */}
        <button
          onClick={handleCopy}
          className="message-copy-btn absolute top-2 right-2"
          title={copied ? "Copied!" : "Copy message"}
          aria-label="Copy message"
        >
          {copied ? (
            <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          ) : (
            <svg className="w-4 h-4 text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
          )}
        </button>
      </div>
    </div>
  );
}
