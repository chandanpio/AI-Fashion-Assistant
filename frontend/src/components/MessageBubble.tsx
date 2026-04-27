import { ResponseRenderer } from "./ResponseRenderer";
import type { Message } from "../types/message";
import { useState } from "react";

type Props = {
  message: Message;
};

export function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);
  const [isProcessingExpanded, setIsProcessingExpanded] = useState(false);

  const handleCopy = async () => {
    const textToCopy = message.content;
    await navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Use full-width layout for assistant messages with detected_intent or when streaming
  const useFullWidthLayout = message.role === "assistant" && 
    (message.detected_intent || message.isStreaming);

  if (useFullWidthLayout) {
    return (
      <div className="w-full mb-8 flex flex-col items-start animate-fadeInUp group">
        {/* Header with avatar and status */}
        <div className="flex items-center gap-3 mb-4 px-1">
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-blue-500 via-purple-500 to-indigo-600 flex items-center justify-center shrink-0 shadow-lg ring-2 ring-blue-200/50">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <div className="flex flex-col flex-1">
            <div className="flex items-center gap-2">
              <span className="text-sm font-semibold text-slate-800">AI Assistant</span>
              <span className="text-xs px-2.5 py-1 rounded-full bg-green-100/60 text-green-700 font-medium">●</span>
            </div>
            {message.timestamp && (
              <span className="text-xs text-slate-400 font-medium">
                {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </span>
            )}
          </div>
        </div>

        {/* Processing Steps - Like ChatGPT/Gemini (collapsible) */}
        {(message.processingSteps && message.processingSteps.length > 0) && (
          <div className={`w-full mb-3 rounded-lg border transition-all duration-300 ${
            isProcessingExpanded 
              ? 'border-blue-300 bg-blue-50 p-4' 
              : 'border-gray-300 bg-gray-50 p-3 cursor-pointer hover:bg-gray-100'
          }`}>
            {/* Header - Click to toggle */}
            <button
              onClick={() => setIsProcessingExpanded(!isProcessingExpanded)}
              className="w-full flex items-center justify-between text-left"
            >
              <div className="flex items-center gap-2">
                {isProcessingExpanded ? (
                  <>
                    <svg className="w-4 h-4 text-blue-600 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                    <span className="text-sm font-medium text-blue-700">🤖 Thinking...</span>
                  </>
                ) : (
                  <>
                    <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                    </svg>
                    <span className="text-sm font-medium text-gray-700">Show thinking ({message.processingSteps?.length || 0} steps)</span>
                  </>
                )}
              </div>
              <svg className={`w-4 h-4 text-gray-600 transition-transform ${isProcessingExpanded ? 'rotate-90' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7-7m0 0l-7 7m7-7v12" />
              </svg>
            </button>

            {/* Processing Steps List - Hidden when collapsed */}
            {isProcessingExpanded && (message.processingSteps && message.processingSteps.length > 0) && (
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

        {/* Status indicator - Show ONLY during streaming, hide when done */}
        {message.isStreaming && message.status && message.status.length > 0 && (
          <div className="w-full bg-gradient-to-r from-blue-50 to-purple-50 border-2 border-blue-400 rounded-lg px-3 py-2.5 mb-2 sm:mb-3 shadow-lg animate-fadeInUp">
            <div className="flex items-center gap-2 mb-2">
              <svg className="w-5 h-5 text-blue-600 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              <div>
                <div className="text-sm font-bold text-blue-800">🤖 AI is thinking...</div>
                <div className="text-xs text-blue-600 mt-0.5 hidden sm:block">Processing your request step-by-step</div>
              </div>
            </div>
            <div className="space-y-1 max-h-40 overflow-y-auto bg-white/50 rounded-lg p-2.5">
              {message.status.map((s, i) => {
                const statusText = String(s || '');
                return (
                  <div 
                    key={statusText} 
                    className="flex items-start gap-2 animate-fadeInUp"
                    style={{ animationDelay: `${i * 0.02}s` }}
                  >
                    <span className="text-blue-500 text-sm leading-none mt-0.5 flex-shrink-0">→</span>
                    <span className="text-xs text-gray-700 leading-snug font-normal">{statusText}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Response content - with ResponseRenderer for new format */}
        {message.content && (
          <div className="relative w-full px-1">
            {/* Copy button - positioned absolutely in top right corner of message box */}
            <button
              onClick={handleCopy}
              className="absolute top-2 right-2 z-10 opacity-0 group-hover:opacity-100 w-7 h-7 bg-gradient-to-br from-slate-200 to-slate-100 hover:from-blue-200 hover:to-blue-100 rounded-lg shadow-sm transition-all hover:scale-110 active:scale-95 flex items-center justify-center"
              aria-label="Copy message"
              title="Copy message"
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
            
            <div className="bg-white/95 backdrop-blur-sm rounded-lg shadow-lg hover:shadow-xl border border-slate-100/80 overflow-hidden transition-all duration-200">
              <div className="p-3 sm:p-4">
                <ResponseRenderer
                  answer={message.content}
                  detected_intent={message.detected_intent}
                  data_type={message.data_type}
                  _weather_data={message._weather_data}
                  _forecast_days={message._forecast_days}
                  sources={message.sources}
                />
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  // Simple bubble layout for user messages and assistant messages without detected_intent
  return (
    <div className={`mb-2 sm:mb-3 ${isUser ? "flex flex-col items-end" : "flex flex-col items-start"} sm:flex-row ${isUser ? "sm:flex-row-reverse" : "sm:flex-row"} sm:gap-3 animate-fadeInUp group`}>
      {/* Avatar and Username */}
      <div className="flex items-center gap-2 mb-2 sm:flex-col sm:items-center sm:gap-1.5 sm:mb-0 sm:flex-shrink-0 sm:w-auto">
        {isUser ? (
          <div className="w-8 h-8 sm:w-10 sm:h-10 rounded-full bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500 flex items-center justify-center shrink-0 shadow-md ring-2 ring-indigo-200/50">
            <svg className="w-5 h-5 sm:w-6 sm:h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
            </svg>
          </div>
        ) : null}
        <div className="flex items-center gap-2 sm:flex-col sm:items-center sm:gap-0.5">
          <span className={`text-xs font-bold tracking-tight ${isUser ? "text-indigo-600" : "text-blue-600"}`}>
            {isUser ? "You" : "Assistant"}
          </span>
          <span className="text-xs text-slate-400 shrink-0 font-medium hidden sm:block">
            {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        </div>
      </div>

      {/* Message Content - Bubble */}
      <div className={`w-full sm:flex-1 sm:max-w-2xl min-w-0 ${isUser ? "items-end" : "items-start"} relative`}>
        {isUser ? (
          // User message - indigo/purple gradient matching theme
          <div className="relative bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-600 text-white rounded-lg px-3 py-2 sm:px-4 sm:py-2.5 shadow-md border border-indigo-400/30 transition-shadow hover:shadow-lg group/bubble">
            <p className="text-xs sm:text-sm leading-relaxed font-normal">{message.content}</p>
            
            {/* Copy button - shows on hover */}
            <button
              onClick={handleCopy}
              className="absolute top-2 right-2 w-7 h-7 bg-white/10 backdrop-blur-sm hover:bg-white/20 rounded-lg opacity-0 group-hover/bubble:opacity-100 transition-all hover:scale-110 active:scale-95 flex items-center justify-center"
              aria-label="Copy message"
              title="Copy message"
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
          </div>
        ) : (
          // Assistant message without blocks - subtle card
          <div className="bg-white rounded-lg shadow-md hover:shadow-lg border border-gray-200 overflow-hidden transition-all relative group/message">
            <div className="px-3 py-2.5 sm:px-4 sm:py-3">
              <p className="text-xs sm:text-sm leading-relaxed font-normal text-gray-800">{message.content}</p>
            </div>
            {/* Copy button */}
            <button
              onClick={handleCopy}
              className="absolute top-2 right-2 z-10 opacity-0 group-hover/message:opacity-100 w-7 h-7 bg-gray-100 hover:bg-blue-100 rounded-lg shadow-sm transition-all hover:scale-110 active:scale-95 flex items-center justify-center"
              aria-label="Copy message"
              title="Copy"
            >
              {copied ? (
                <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              ) : (
                <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              )}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
