import { useState, useRef } from "react";
import { flushSync } from "react-dom";
import type { Message } from "../types/message";

/**
 * Hook for streaming chat responses from backend
 * Phase 3: Simplified to handle new response format (no block generation)
 * 
 * Event types handled:
 * - status: Status updates during processing
 * - response: Final response with detected_intent, sources, etc.
 * - finalize: Stream complete
 */
export function useChatStream() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const isFinalizedRef = useRef(false);
  const abortControllerRef = useRef<AbortController | null>(null);
  const currentMessageIdRef = useRef<string>("");

  const API_BASE = "http://localhost:8000";

  function updateMessageStreaming(streaming: boolean) {
    flushSync(() => {
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === currentMessageIdRef.current
            ? { ...msg, isStreaming: streaming }
            : msg
        )
      );
    });
  }

  function updateMessageStatus(statusOrUpdater: string[] | ((prev: string[]) => string[])) {
    flushSync(() => {
      setMessages((prev) => {
        const updated = prev.map((msg) => {
          if (msg.id === currentMessageIdRef.current) {
            const currentStatus = msg.status || [];
            const newStatus = typeof statusOrUpdater === 'function' 
              ? statusOrUpdater(currentStatus) 
              : statusOrUpdater;
            return { ...msg, status: newStatus };
          }
          return msg;
        });
        return updated;
      });
    });
  }

  function startStream(query: string) {
    // Cancel any existing request
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    // Create user message
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: "user",
      content: query,
      timestamp: Date.now(),
    };

    // Create assistant message placeholder
    const assistantMessageId = `assistant-${Date.now()}`;
    currentMessageIdRef.current = assistantMessageId;
    const assistantMessage: Message = {
      id: assistantMessageId,
      role: "assistant",
      content: "",
      status: [],
      timestamp: Date.now(),
      isStreaming: true,
    };

    setMessages((prev) => [...prev, userMessage, assistantMessage]);
    setIsStreaming(true);
    isFinalizedRef.current = false;

    const abortController = new AbortController();
    abortControllerRef.current = abortController;

    // POST request to backend
    fetch(`${API_BASE}/chat/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        user_id: "demo",
        question: query,
      }),
      signal: abortController.signal,
    })
      .then((response) => {
        console.log(`🔗 Fetch response received:`, {
          ok: response.ok,
          status: response.status,
          statusText: response.statusText,
          contentType: response.headers.get("content-type"),
          hasBody: !!response.body
        });
        
        if (!response.ok || !response.body) {
          throw new Error(`Failed to start stream: ${response.statusText} (${response.status})`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let currentEvent = "";

        function processStream() {
          reader.read().then(({ done, value }) => {
            if (done) {
              console.log(`✅ Stream completed successfully`);
              if (!isFinalizedRef.current) {
                setIsStreaming(false);
                updateMessageStreaming(false);
              }
              abortControllerRef.current = null;
              return;
            }

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop() || "";

            console.log(`📡 Received ${lines.length} line(s) from stream`);

            for (const line of lines) {
              if (line.startsWith("event: ")) {
                currentEvent = line.substring(7).trim();
                console.log(`  📌 Event type: ${currentEvent}`);
              } else if (line.startsWith("data: ")) {
                const dataStr = line.substring(6).trim();
                if (!dataStr) continue;

                try {
                  const data = JSON.parse(dataStr);
                  console.log(`  📦 Parsed data for event: ${currentEvent}`, {
                    dataKeys: Object.keys(data),
                  });
                  handleStreamEvent(currentEvent, data);
                  currentEvent = "";
                } catch (err) {
                  console.error("❌ Failed to parse SSE data:", { error: err });
                }
              }
            }

            processStream();
          }).catch((err) => {
            if (err.name !== 'AbortError') {
              console.error("❌ Stream read error:", err);
              if (!isFinalizedRef.current) {
                updateMessageStatus(["❌ Connection error. Please try again."]);
                setIsStreaming(false);
                updateMessageStreaming(false);
              }
            }
            abortControllerRef.current = null;
          });
        }

        processStream();
      })
      .catch((err) => {
        if (err.name !== 'AbortError') {
          console.error("❌ Stream error:", { name: err.name, message: err.message });
          updateMessageStatus(["❌ Network error. Please check your connection and try again."]);
          setIsStreaming(false);
          updateMessageStreaming(false);
        } else {
          console.log(`✋ Stream aborted by user`);
        }
        abortControllerRef.current = null;
      });
  }

  function handleStreamEvent(eventType: string, data: any) {
    switch (eventType) {
      case "status":
        // Collect processing steps: starting → processing → generating → done
        console.log(`📝 Status update:`, data.message);
        flushSync(() => {
          setMessages((prev) =>
            prev.map((msg) => {
              if (msg.id === currentMessageIdRef.current) {
                const newStep = {
                  message: data.message,
                  stage: data.stage || "processing",
                  timestamp: Date.now(),
                };
                
                return {
                  ...msg,
                  stage: data.stage,
                  processingSteps: [...(msg.processingSteps || []), newStep],
                  // Set default to not-collapsed on first step (show expanded by default)
                  isProcessingCollapsed: msg.isProcessingCollapsed ?? false,
                };
              }
              return msg;
            })
          );
        });
        break;

      case "response":
        // Response arrived: collapse processing steps and show response
        console.log(`📨 Received response event:`, {
          intent: data.detected_intent,
          componentsCount: data.components?.length || 0,
          answerLength: data.answer?.length,
        });
        
        flushSync(() => {
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === currentMessageIdRef.current
                ? {
                    ...msg,
                    content: data.answer || "",
                    detected_intent: data.detected_intent,
                    sources: data.sources || [],
                    data_type: data.data_type,
                    components: data.components,  // NEW: structured components array
                    _weather_data: data._weather_data,  // Legacy support
                    _forecast_days: data._forecast_days,  // Legacy support
                    stage: "done",
                    isProcessingCollapsed: true,  // Hide processing steps once response is ready
                  }
                : msg
            )
          );
        });
        break;

      case "finalize":
        setIsStreaming(false);
        updateMessageStreaming(false);
        break;

      default:
        console.warn("⚠️ Unknown event type:", eventType);
    }
  }

  return {
    messages,
    isStreaming,
    startStream,
  };
}
