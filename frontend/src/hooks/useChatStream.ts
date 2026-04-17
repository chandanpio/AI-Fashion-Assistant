import { useReducer, useState, useRef, useEffect } from "react";
import { flushSync } from "react-dom";
import { blockReducer } from "../reducers/blockReducer";
import type { Block } from "../types/blocks";
import type { Message } from "../types/message";

export function useChatStream() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [blocks, dispatch] = useReducer(blockReducer, []);
  const [isStreaming, setIsStreaming] = useState(false);
  const isFinalizedRef = useRef(false);
  const abortControllerRef = useRef<AbortController | null>(null);
  const currentMessageIdRef = useRef<string>("");

  const API_BASE = "http://localhost:8000";

  // Update message blocks whenever blocks change
  useEffect(() => {
    if (currentMessageIdRef.current && blocks.length > 0) {
      console.log(`🔄 useChatStream: updating message blocks:`, {
        currentMessageId: currentMessageIdRef.current,
        blockCount: blocks.length,
        blockTypes: blocks.map(b => (b as any).type),
        blockIds: blocks.map(b => (b as any).id),
      });
      setMessages((prev) => {
        const updated = prev.map((msg) => {
          if (msg.id === currentMessageIdRef.current) {
            console.log(`  ✅ Updated message ${msg.id} with ${blocks.length} blocks`);
            return { ...msg, blocks: [...blocks] };
          }
          return msg;
        });
        return updated;
      });
    }
  }, [blocks]);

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
      timestamp: new Date(),
    };

    // Create assistant message placeholder
    const assistantMessageId = `assistant-${Date.now()}`;
    currentMessageIdRef.current = assistantMessageId;
    const assistantMessage: Message = {
      id: assistantMessageId,
      role: "assistant",
      content: "",
      blocks: [],
      status: [],
      timestamp: new Date(),
      isStreaming: true,
    };

    setMessages((prev) => [...prev, userMessage, assistantMessage]);
    dispatch({ type: "RESET" });
    setIsStreaming(true);
    isFinalizedRef.current = false;

    const abortController = new AbortController();
    abortControllerRef.current = abortController;

    // Use POST method to send request body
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
            buffer = lines.pop() || ""; // Keep incomplete line in buffer

            console.log(`📡 Received ${lines.length} line(s) from stream:`, {
              valueLength: value.length,
              decodedLength: decoder.decode(value, { stream: true }).length,
              linesCount: lines.length,
              bufferLength: buffer.length
            });

            for (const line of lines) {
              if (line.startsWith("event: ")) {
                currentEvent = line.substring(7).trim();
                console.log(`  📌 Event type: ${currentEvent}`);
              } else if (line.startsWith("data: ")) {
                const dataStr = line.substring(6).trim();
                if (!dataStr) continue;

                try {
                  const data = JSON.parse(dataStr);
                  console.log(`  📦 Parsed data:`, {
                    eventType: currentEvent,
                    dataKeys: Object.keys(data),
                    blockType: data.block?.type,
                    dataLength: JSON.stringify(data).length
                  });
                  handleStreamEvent(currentEvent, data);
                  currentEvent = ""; // Reset after handling
                } catch (err) {
                  console.error("❌ Failed to parse SSE data:", { error: err, dataStr: dataStr.substring(0, 100) });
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
          console.error("❌ Stream error:", { name: err.name, message: err.message, stack: err.stack });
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
        console.log(`📝 Status update:`, data.message);
        updateMessageStatus((prev) => [...(prev || []), data.message]);
        break;

      case "block_emit":
        console.log(`📨 Received block_emit event:`, {
          type: data.block?.type,
          id: data.block?.id,
          fullBlock: data.block,
          headers: data.block?.headers,
          rowCount: data.block?.rows?.length,
          contentLength: data.block?.content?.length || "N/A",
          contentPreview: data.block?.content?.substring?.(0, 100)
        });
        flushSync(() => {
          dispatch({
            type: "BLOCK_CREATE",
            block: data.block as Block,
          });
        });
        break;

      case "response":
        // Phase 3: Handle new response format (no block generation on backend)
        // Response contains: answer, detected_intent, sources, data_type, _weather_data, _forecast_days, etc.
        console.log(`📨 Received response event:`, {
          intent: data.detected_intent,
          dataType: data.data_type,
          answerLength: data.answer?.length,
          sourceCount: data.sources?.length || 0,
          hasWeatherData: !!data._weather_data,
          forecastDays: data._forecast_days?.length || 0,
        });
        
        // Debug: Log forecast structure if present
        if (data._forecast_days && data._forecast_days.length > 0) {
          console.log("🌦️ Forecast structure:", {
            count: data._forecast_days.length,
            firstDay: data._forecast_days[0],
            keys: Object.keys(data._forecast_days[0])
          });
        }
        
        // Update assistant message with response data
        flushSync(() => {
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === currentMessageIdRef.current
                ? {
                    ...msg,
                    content: data.answer || "",
                    detected_intent: data.detected_intent,
                    sources: data.sources || [],
                    blocks: data.blocks || [],
                    trace: data.trace || [],
                    data_type: data.data_type,           // New field
                    _weather_data: data._weather_data,   // Current weather data
                    _forecast_days: data._forecast_days, // 7-day forecast
                  }
                : msg
            )
          );
        });
        break;

      case "block_create":
        console.log(`📨 Received block_create event:`, {
          type: data.block?.type,
          id: data.block?.id,
          fullBlock: data.block,
          headers: data.block?.headers,
          rowCount: data.block?.rows?.length,
          contentLength: data.block?.content?.length
        });
        flushSync(() => {
          dispatch({
            type: "BLOCK_CREATE",
            block: data.block as Block,
          });
        });
        break;

      case "block_delta":
        flushSync(() => {
          dispatch({
            type: "BLOCK_DELTA",
            blockId: data.block_id,
            delta: data.delta,
          });
        });
        break;

      case "block_insert_after":
        flushSync(() => {
          dispatch({
            type: "BLOCK_INSERT_AFTER",
            afterId: data.after_block_id,
            block: data.block as Block,
          });
        });
        break;

      case "finalize":
        isFinalizedRef.current = true;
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
