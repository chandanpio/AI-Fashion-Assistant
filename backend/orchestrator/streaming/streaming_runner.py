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


def should_include_trace(trace: str) -> bool:
    """Filter to only important trace messages (reduce verbosity from 22+ → ~5-6 messages)"""
    trace_lower = trace.lower()
    
    # EXCLUDE patterns (verbose internal details)
    exclude_keywords = [
        "[20",  # Timestamps like [2026-04-25T
        "detector:",  # Detection details
        "routing to",  # Routing messages
        "planning multi-step",  # Generic message
        "query complexity",  # Complexity score
        "step 1:",  # Step descriptions
        "step 2:",
        "step 3:",
        "step 4:",
        "step 5:",
        "step 1/",  # Step progress indicators
        "step 2/",
        "substituted <result",  # Substitution markers
        "aggregating step",  # Aggregation process
        "synthesized",  # Results synthesized
        "validating final",  # Validation process
        "high confidence",  # Confidence checks
        "skipping retries",  # Retry logic
        "executing multi-step",  # Generic execution
    ]
    
    # Check exclusions
    for keyword in exclude_keywords:
        if keyword in trace_lower:
            return False
    
    # INCLUDE only these important patterns
    include_keywords = [
        "received your query",
        "complex path",
        "simple path", 
        "plan generated:",
        "executed",
        "results synthesized",
        "answer validated",
        "preparing response",
        "done",
    ]
    
    for keyword in include_keywords:
        if keyword in trace_lower:
            return True
    
    return False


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
        detected_route = None  # Track which path we take
        
        for event in orchestrator.stream(initial_state):
            for node_name, node_state in event.items():
                # Track routing decision
                if node_name == "detector" and not detected_route:
                    execution_type = node_state.get("execution_type")
                    if execution_type == "simple":
                        detected_route = "simple"
                        yield emit_status("Simple query detected → fast response", "processing")
                    else:
                        detected_route = "complex"
                        yield emit_status("Complex query detected → detailed analysis", "processing")
                
                # Stream IMPORTANT trace entries only (filtered for user-facing display)
                if "trace" in node_state:
                    traces = node_state.get("trace", [])
                    for trace in traces[last_trace_index:]:
                        # Only send important traces to frontend
                        if should_include_trace(trace):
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
        
        # ===== Extract formatted response if available =====
        formatted_response = final_state.get("_formatted_response", {})
        
        yield emit_status("Preparing response", "generating")
        
        # ===== PHASE 5: Build Components Array from content_data =====
        # Convert backend's content_data into structured components for frontend
        components = []
        
        # Extract content_data and map to components
        content_data = formatted_response.get("content_data", {}) or final_state.get("content_data", {})
        if content_data and isinstance(content_data, dict):
            content_type = content_data.get("type", "").lower()
            content_obj = content_data.get("data", {})
            
            # Map to component structure
            if content_type == "weather":
                # Weather data already in state via detector
                if final_state.get("_weather_data"):
                    components.append({
                        "type": "weather",
                        "data": final_state.get("_weather_data"),
                        "forecast": final_state.get("_forecast_days", [])
                    })
            elif content_type == "comparison":
                # Comparison table component
                if content_obj:
                    components.append({
                        "type": "comparison",
                        "data": content_obj
                    })
            elif content_type == "table":
                # Generic table component
                if content_obj:
                    components.append({
                        "type": "table",
                        "data": content_obj
                    })
            elif content_type == "product":
                # Product card component
                if content_obj:
                    components.append({
                        "type": "product",
                        "data": content_obj
                    })
            elif content_type == "outfit":
                # Outfit recommendation component
                if content_obj:
                    components.append({
                        "type": "outfit",
                        "data": content_obj
                    })
            elif content_type == "gallery":
                # Image gallery component
                if content_obj:
                    components.append({
                        "type": "gallery",
                        "data": content_obj
                    })
            elif content_type == "markdown":
                # Markdown text component (for explanations, etc)
                if content_obj:
                    components.append({
                        "type": "markdown",
                        "data": content_obj
                    })
            # Add more types as needed
        
        # ===== PHASE 5: Return Structured Response =====
        # Standardized response format with components array
        # Backend sends structured data, frontend renders based on component types
        
        response_data = {
            "answer": answer,
            "detected_intent": detected_intent,
            "components": components,  # Main structured components array
            "sources": [{"title": s.get("title", "Source"), "url": s.get("url", "")} 
                       for s in sources] if sources else [],
            # Legacy fields for backward compatibility
            "data_type": final_state.get("data_type"),
            "_weather_data": final_state.get("_weather_data"),
            "_forecast_days": final_state.get("_forecast_days"),
            "blocks": final_state.get("blocks") or []
        }
        
        logger.info(f"✅ Response ready: Intent={detected_intent}, Components={len(components)}, Answer length={len(answer)}")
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


