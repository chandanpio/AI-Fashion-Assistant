"""
Phase 3 Streaming Runner

Handles progressive block generation and streaming via SSE.
Supports both lazy (after execution) and eager (during execution) block emission.
"""

import json
import asyncio
import time
from typing import Any, Generator
from orchestrator.orchestrator import orchestrator
from orchestrator.state import OrchestratorState
from loguru import logger


def sse(event: str, payload: Any) -> str:
    """Format message as Server-Sent Event"""
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


def emit_status(message: str, stage: str = "processing") -> str:
    """Emit status update with rich emoji"""
    emoji_map = {
        "starting": "💬",
        "intent": "🧠",
        "planning": "📋",
        "executing": "⚙️",
        "aggregating": "📊",
        "generating": "✨",
        "done": "✅",
    }
    emoji = emoji_map.get(stage, "→")
    return sse("status", {"message": f"{emoji} {message}", "stage": stage})


def stream_query(user_id: str, query: str) -> Generator[str, None, None]:
    """
    Stream query response with progressive block generation.
    
    Supports Phase 3 eager block generation:
    - Blocks are created and emitted as orchestrator progresses
    - Progressive rendering = faster perceived response
    - Graceful fallback on errors
    
    Args:
        user_id: User identifier
        query: User's natural language query
        
    Yields:
        SSE formatted strings for frontend consumption
    """
    try:
        # ===== PHASE 1: Initial Status =====
        yield emit_status("Received your query", "starting")
        
        # ===== PHASE 2: Initialize State =====
        initial_state: OrchestratorState = {
            "user_id": user_id,
            "query": query,
            "intent": None,
            "candidate_source": None,
            "answer": None,
            "sources": [],
            "rag_supported": None,
            "validated": None,
            "trace": [],
            
            # Phase 1-2 fields
            "plan": [],
            "steps": [],
            "iteration": 0,
            "max_iterations": 3,
            "execution_mode": None,
            "lightweight_detected": None,
            "tool_sources": {},
            
            # Phase 3 fields
            "blocks": [],
            "detected_intent": None,
            "block_strategy": [],
            "block_generation_context": {},
        }
        
        # ===== PHASE 3: Run Orchestrator =====
        final_state = None
        last_trace_index = 0
        
        for event in orchestrator.stream(initial_state):
            for node_name, node_state in event.items():
                # Stream new trace entries
                if "trace" in node_state:
                    traces = node_state.get("trace", [])
                    for trace in traces[last_trace_index:]:
                        yield emit_status(trace, "processing")
                    last_trace_index = len(traces)
                
                # Store final state
                final_state = node_state
        
        # Use final state or fallback to initial
        if final_state is None:
            final_state = initial_state
        
        # ===== PHASE 4: Extract Data =====
        answer = final_state.get("answer") or "No answer generated"
        sources = final_state.get("sources") or []
        detected_intent = final_state.get("detected_intent") or "explanation"
        
        yield emit_status("Preparing response", "generating")
        
        # ===== PHASE 5: Return Raw Response (with blocks support) =====
        # Phase 3 Refactor: Skip backend rendering, let frontend handle it
        # This eliminates the 20+ second bottleneck from build_ui_blocks()
        #
        # Response format matches frontend's ResponseRenderer expectations:
        # - answer: markdown content for rendering
        # - detected_intent: intent for smart routing (card, table, text, etc)
        # - blocks: structured blocks (weather_card, etc) from handlers
        # - sources: source references
        #
        # Frontend will decide which renderer to use based on blocks or detected_intent
        
        response_data = {
            "answer": answer,
            "detected_intent": detected_intent,
            "data_type": final_state.get("data_type"),  # Weather, calculation, etc
            "_weather_data": final_state.get("_weather_data"),  # Structured weather JSON
            "_forecast_days": final_state.get("_forecast_days"),  # 7-day forecast data
            "sources": [{"title": s.get("title", "Source"), "url": s.get("url", "")} 
                       for s in sources] if sources else [],
            "blocks": final_state.get("blocks") or []  # Include blocks from handlers (Phase 0+)
        }
        
        logger.info(f"✅ Response ready: Intent={detected_intent}, DataType={response_data.get('data_type')}, Forecast={len(response_data.get('_forecast_days') or [])}, Answer length={len(answer)}")
        yield sse("response", response_data)
        
        # ===== PHASE 6: Finalize =====
        confidence = 0.0
        if final_state.get("validated"):
            if final_state.get("candidate_source") == "rag":
                confidence = 0.9
            elif final_state.get("candidate_source") == "web":
                confidence = 0.7
            else:
                confidence = 0.8
        else:
            confidence = 0.5
        
        yield emit_status("Done!", "done")
        yield sse("finalize", {
            "confidence": confidence,
            "intent": detected_intent,
            "source_count": len(sources),
        })
    
    except Exception as e:
        logger.exception(f"Stream query error: {e}")
        yield sse("error", {
            "message": f"An error occurred: {str(e)}",
            "type": "fatal"
        })
        yield sse("finalize", {"confidence": 0.0})


