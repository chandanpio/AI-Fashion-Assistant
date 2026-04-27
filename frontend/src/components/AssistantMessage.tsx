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
 * - Processing steps (ChatGPT/Gemini style thinking display)
 */
export function AssistantMessage({ message, isFirstInGroup }: Props) {
  const [copied, setCopied] = useState(false);
  const [expandedProcessing, setExpandedProcessing] = useState(false);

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
  const hasProcessingSteps = message.processingSteps && message.processingSteps.length > 0;
  
  // Show expanded by default while processing, collapse when response arrives unless user manually opens it
  const shouldShowExpanded = message.isStreaming || expandedProcessing;
  const isCollapsed = message.content && !message.isStreaming && !expandedProcessing;

  return (
    <div className="flex flex-col gap-2 w-full group">
      {/* Show name and timestamp only on first message in group */}
      {isFirstInGroup && (
        <div className="message-header">
          <span className="font-semibold text-slate-700">AI Assistant</span>
          <span className="text-xs px-2 py-0.5 rounded-full bg-green-100/60 text-green-700 font-medium">●</span>
          {message.timestamp && (
            <span className="text-xs text-slate-400">
              {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          )}
        </div>
      )}

      {/* Processing Steps - Like ChatGPT/Gemini (collapsible thinking) */}
      {hasProcessingSteps && (
        <div className={`rounded-lg border transition-all duration-300 ${
          isCollapsed
            ? 'border-gray-300 bg-gray-50 p-3 cursor-pointer hover:bg-gray-100' 
            : 'border-blue-300 bg-blue-50 p-4'
        }`}>
          {/* Header - Click to toggle */}
          <button
            onClick={() => setExpandedProcessing(!expandedProcessing)}
            className="w-full flex items-center justify-between text-left"
          >
            <div className="flex items-center gap-2">
              {isCollapsed ? (
                <>
                  <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                  <span className="text-sm font-medium text-gray-700">Show thinking ({message.processingSteps?.length || 0} steps)</span>
                </>
              ) : message.isStreaming ? (
                <>
                  <svg className="w-4 h-4 text-blue-600 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                  <span className="text-sm font-medium text-blue-700">🤖 Thinking...</span>
                </>
              ) : (
                <>
                  <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0114 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                  <span className="text-sm font-medium text-blue-700">🤖 Thinking (completed)</span>
                </>
              )}
            </div>
            <svg className={`w-4 h-4 text-gray-600 transition-transform ${expandedProcessing ? 'rotate-90' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7-7m0 0l-7 7m7-7v12" />
            </svg>
          </button>

          {/* Processing Steps List - Hidden when collapsed */}
          {shouldShowExpanded && message.processingSteps && (
            <div className="mt-3 space-y-1 text-sm border-t border-blue-200 pt-3">
              {message.processingSteps.map((step, idx) => (
                <div key={idx} className="flex items-start gap-2 text-gray-700 animate-fadeInUp">
                  <span className="text-blue-500 text-xs font-bold mt-0.5 flex-shrink-0">→</span>
                  <span className="text-xs leading-relaxed">{step.message}</span>
                </div>
              ))}
            </div>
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
