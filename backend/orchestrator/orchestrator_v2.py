"""
Orchestrator V2 - Hybrid Architecture

Simplified graph with 3 clean paths:
1. SIMPLE: Query → Detector → Formatter → Response
2. COMPLEX: Query → Planner → Executor → Aggregator → Validator → Formatter → Response
3. CONFIDENCE: High confidence answers skip validator

Features:
- Streaming events at each stage
- Standardized response format with content_data
- Early exit for high confidence answers
- Retry on validation failure
"""

from langgraph.graph import StateGraph, END
from orchestrator.state import OrchestratorState
from orchestrator.validator import route_after_validation
from orchestrator.nodes import (
    detector_node,
    formatter_node,
)
from orchestrator.legacy_nodes import (
    planner_node, 
    executor_node, 
    aggregator_node,
    validate_final_answer_node,
)
from loguru import logger
from datetime import datetime
import uuid


def build_orchestrator():
    """
    Build the orchestrator graph with 3 clean paths:
    1. Simple (detector → formatter)
    2. Complex (planner → executor → aggregator → validator → formatter)
    3. Confidence-based early exit (skip validator if high confidence)
    """
    graph = StateGraph(OrchestratorState)

    # ===== ADD NODES (Only essential nodes) =====
    graph.add_node("detector", detector_node)
    graph.add_node("planner", planner_node)
    graph.add_node("executor", executor_node)
    graph.add_node("aggregator", aggregator_node)
    graph.add_node("validator", validate_final_answer_node)
    graph.add_node("formatter", formatter_node)  # NEW: Final response formatting

    # ===== ENTRY POINT =====
    graph.set_entry_point("detector")

    # ===== ROUTING: DETECTOR → Simple or Complex Path =====
    def route_after_detector(state: OrchestratorState) -> str:
        """Route based on execution type classification"""
        execution_type = state.get("execution_type")
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🔀 DETECTOR ROUTING")
        logger.info(f"  Execution Type: {execution_type}")
        logger.info(f"  Detected Intent: {state.get('detected_intent')}")
        
        if execution_type == "simple":
            logger.info(f"  → Route: SIMPLE PATH (formatter)")
            logger.info(f"{'='*80}\n")
            return "formatter"
        else:
            logger.info(f"  → Route: COMPLEX PATH (planner)")
            logger.info(f"{'='*80}\n")
            return "planner"
    
    graph.add_conditional_edges(
        "detector",
        route_after_detector,
        {
            "formatter": "formatter",  # Simple path
            "planner": "planner",      # Complex path
        }
    )

    # ===== COMPLEX PATH: Planner → Executor → Aggregator =====
    graph.add_edge("planner", "executor")
    graph.add_edge("executor", "aggregator")
    
    # ===== AGGREGATOR → Confidence-based routing =====
    def route_after_aggregator(state: OrchestratorState) -> str:
        """Route based on answer confidence (early exit pattern)"""
        confidence = state.get("answer_confidence", 0.0)
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📊 CONFIDENCE CHECK (After Aggregator)")
        logger.info(f"  Confidence Score: {confidence:.2f}")
        
        # Confidence threshold for skipping validation
        if confidence >= 0.85:
            logger.info(f"  ✓ HIGH CONFIDENCE - Skipping Validator")
            logger.info(f"  → Route: formatter (fast path)")
            logger.info(f"{'='*80}\n")
            return "formatter"
        else:
            logger.info(f"  ⚠ LOW CONFIDENCE - Running Validator")
            logger.info(f"  → Route: validator")
            logger.info(f"{'='*80}\n")
            return "validator"
    
    graph.add_conditional_edges(
        "aggregator",
        route_after_aggregator,
        {
            "formatter": "formatter",
            "validator": "validator"
        }
    )
    
    # ===== VALIDATOR → Retry or Done =====
    graph.add_conditional_edges(
        "validator",
        route_after_validation,
        {
            "done": "formatter",        # Valid → format and end
            "retry_planner": "planner"  # Invalid → retry planning
        }
    )
    
    # ===== ALL PATHS → Formatter → END =====
    graph.add_edge("formatter", END)

    return graph.compile()


# Build the orchestrator instance
orchestrator = build_orchestrator()


def handle_query(user_id: str, query: str) -> dict:
    """
    Handle user query with the new orchestrator V2.
    
    Args:
        user_id: User identifier
        query: User's query string
    
    Returns:
        OrchestratorResponse dict with answer, content_data, sources, etc.
    """
    # Generate unique query ID for tracking
    query_id = f"q_{uuid.uuid4().hex[:8]}"
    
    # Initialize state with new fields
    initial_state: OrchestratorState = {
        "user_id": user_id,
        "query": query,
        "query_id": query_id,
        
        # Execution
        "execution_type": None,  # Will be set by detector
        "iteration": 0,
        "max_iterations": 3,
        
        # Detection
        "detected_intent": None,
        "confidence_reasoning": None,
        
        # Response
        "answer": None,
        "content_data": {},
        "sources": [],
        "answer_confidence": 0.0,
        
        # Complex path
        "plan": [],
        "steps": [],
        "tool_sources": {},
        "validated": None,
        
        # Streaming
        "streaming_events": [],
        
        # Legacy (phase out)
        "query_complexity": None,
        "lightweight_detected": None,
        "trace": [f"[{datetime.now().isoformat()}] Received query: {query[:50]}..."],
        "blocks": [],
        
        # Internal
        "_step_sources": {},
        "_weather_data": None,
        "_forecast_days": None,
    }

    try:
        logger.info(f"\n{'='*80}")
        logger.info(f"🚀 ORCHESTRATOR V2 - NEW QUERY")
        logger.info(f"  Query ID: {query_id}")
        logger.info(f"  User: {user_id}")
        logger.info(f"  Query: {query[:100]}...")
        logger.info(f"  Timestamp: {datetime.now().isoformat()}")
        logger.info(f"{'='*80}\n")

        # Invoke orchestrator graph
        final_state = orchestrator.invoke(initial_state)

        # Handle edge case: validated=False
        if final_state.get("validated") is False:
            final_state["answer"] = (
                "I couldn't find a reliable answer. Please try rephrasing your question."
            )

        logger.info(f"\n{'='*80}")
        logger.info(f"🎁 RESPONSE READY")
        logger.info(f"  Intent: {final_state.get('detected_intent')}")
        logger.info(f"  Confidence: {final_state.get('answer_confidence', 0):.2f}")
        logger.info(f"  Answer Length: {len(final_state.get('answer', ''))} chars")
        logger.info(f"  Sources: {len(final_state.get('sources', []))} found")
        logger.info(f"{'='*80}\n")

        # Return standardized response
        return {
            "answer": final_state.get("answer"),
            "detected_intent": final_state.get("detected_intent"),
            "content_data": final_state.get("content_data", {}),
            "sources": final_state.get("sources", []),
            "metadata": {
                "confidence": final_state.get("answer_confidence", 0.0),
                "response_time_ms": 0,  # Will be calculated in streaming endpoint
                "used_tools": list(set(final_state.get("tool_sources", {}).values())),
                "iterations": final_state.get("iteration", 0),
                "execution_type": final_state.get("execution_type"),
            },
            "trace": final_state.get("trace", []),
        }

    except Exception as e:
        logger.error(f"❌ Orchestrator Error: {str(e)}", exc_info=True)
        return {
            "answer": f"An error occurred: {str(e)}",
            "detected_intent": "error",
            "content_data": {},
            "sources": [],
            "metadata": {
                "confidence": 0.0,
                "response_time_ms": 0,
                "used_tools": [],
                "iterations": 0,
                "execution_type": None,
            },
            "trace": initial_state["trace"] + [f"ERROR: {str(e)}"],
        }
