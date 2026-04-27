"""
Streaming Chat Endpoint - Real-time response streaming via SSE.

Implements Server-Sent Events for progressive response updates:
- Query received notification
- Detection phase events
- Planning phase events
- Execution phase events (step by step)
- Aggregation phase events
- Final response delivery

Each event includes metadata and can be parsed by frontend for UI updates.
"""

from fastapi import APIRouter, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from loguru import logger
from datetime import datetime
from typing import Optional, AsyncGenerator, Dict, Any
import json
import asyncio

from orchestrator.orchestrator_v2 import handle_query
from orchestrator.streaming import StreamingStateManager, StreamEventType, create_event

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    """Chat request model."""
    query: str
    user_id: str = "anonymous"
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model."""
    answer: str
    detected_intent: str
    content_data: Dict[str, Any]
    sources: list
    metadata: Dict[str, Any]


async def event_generator(query: str, user_id: str) -> AsyncGenerator[str, None]:
    """
    Generate streaming events for a query execution.
    
    Emits SSE-formatted events as the orchestrator processes the query.
    """
    query_id = f"q_{datetime.now().timestamp()}"
    manager = StreamingStateManager(query_id)
    
    try:
        # 1. Emit query_received event
        event = create_event(
            event_type=StreamEventType.QUERY_RECEIVED,
            query_id=query_id,
            data={"query": query, "user_id": user_id}
        )
        yield event.to_sse()
        await asyncio.sleep(0.01)  # Brief pause for frontend processing
        
        # 2. Start query execution
        logger.info(f"🚀 Starting query execution: {query_id}")
        
        # Invoke orchestrator (this is synchronous, would be async in production)
        try:
            start_time = datetime.now()
            result = handle_query(user_id, query)
            end_time = datetime.now()
            response_time_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # 3. Emit detector_complete event
            event = create_event(
                event_type=StreamEventType.DETECTOR_COMPLETE,
                query_id=query_id,
                data={
                    "detected_intent": result.get("detected_intent"),
                    "confidence": result.get("metadata", {}).get("confidence", 0)
                }
            )
            yield event.to_sse()
            await asyncio.sleep(0.01)
            
            # 4. Emit planning_complete (for complex queries)
            if result.get("metadata", {}).get("execution_type") == "complex":
                event = create_event(
                    event_type=StreamEventType.PLANNING_COMPLETE,
                    query_id=query_id,
                    data={
                        "step_count": len(result.get("trace", [])),
                        "estimated_duration": "varies"
                    }
                )
                yield event.to_sse()
                await asyncio.sleep(0.01)
            
            # 5. Emit response_complete with full answer
            event = create_event(
                event_type=StreamEventType.RESPONSE_COMPLETE,
                query_id=query_id,
                data={
                    "answer": result.get("answer", ""),
                    "detected_intent": result.get("detected_intent"),
                    "content_data": result.get("content_data", {}),
                    "sources": result.get("sources", []),
                    "metadata": {
                        **result.get("metadata", {}),
                        "response_time_ms": response_time_ms,
                    },
                    "trace": result.get("trace", []),
                }
            )
            yield event.to_sse()
            
            logger.info(f"✓ Query {query_id} completed in {response_time_ms}ms")
            
        except Exception as e:
            logger.error(f"❌ Query execution error: {str(e)}", exc_info=True)
            
            # Emit error event
            event = create_event(
                event_type=StreamEventType.ERROR,
                query_id=query_id,
                data={
                    "error": str(e),
                    "error_type": type(e).__name__,
                }
            )
            yield event.to_sse()
    
    except Exception as e:
        logger.error(f"❌ Event generator error: {str(e)}", exc_info=True)
        error_event = {
            "type": "error",
            "timestamp": datetime.now().isoformat(),
            "data": {"error": str(e)}
        }
        yield f"data: {json.dumps(error_event)}\n\n"


@router.post("/stream")
async def chat_stream(request: ChatRequest, background_tasks: BackgroundTasks):
    """
    Stream chat response via Server-Sent Events.
    
    Returns a stream of events as the query is processed.
    
    Example:
    ```
    POST /api/chat/stream
    {
        "query": "What's the weather today?",
        "user_id": "user123"
    }
    ```
    
    Response stream (SSE):
    ```
    data: {"type": "query_received", ...}
    data: {"type": "detector_complete", ...}
    data: {"type": "response_complete", ...}
    ```
    """
    logger.info(f"📨 Chat stream request: {request.query[:50]}...")
    
    return StreamingResponse(
        event_generator(request.query, request.user_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.post("/")
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Non-streaming chat endpoint (fallback).
    
    Returns full response immediately without streaming.
    """
    logger.info(f"💬 Chat request: {request.query[:50]}...")
    
    try:
        result = handle_query(request.user_id, request.query)
        
        return ChatResponse(
            answer=result.get("answer", ""),
            detected_intent=result.get("detected_intent", ""),
            content_data=result.get("content_data", {}),
            sources=result.get("sources", []),
            metadata=result.get("metadata", {})
        )
    except Exception as e:
        logger.error(f"❌ Chat error: {str(e)}", exc_info=True)
        return ChatResponse(
            answer=f"An error occurred: {str(e)}",
            detected_intent="error",
            content_data={},
            sources=[],
            metadata={
                "confidence": 0.0,
                "response_time_ms": 0,
                "used_tools": [],
                "iterations": 0,
                "execution_type": None,
            }
        )
