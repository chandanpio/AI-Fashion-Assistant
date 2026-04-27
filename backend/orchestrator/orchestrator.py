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

def handle_query(user_id: str, query: str):
    initial_state: OrchestratorState = {
        "user_id": user_id,
        "query": query,
        
        # Legacy fields (maintained for compatibility)
        "intent": None,
        "candidate_source": None,
        "rag_supported": None,
        "validated": None,
        
        # Answer fields
        "answer": None,
        "sources": [],
        
        # NEW: Tool-based planning fields
        "plan": [],
        "steps": [],
        "iteration": 0,
        "max_iterations": 3,
        "execution_mode": None,
        "lightweight_detected": None,
        "query_complexity": None,      # OPTIMIZED: Adaptive step allocation
        "answer_confidence": 0.0,      # OPTIMIZED: Early exit if high confidence
        "tool_sources": {},
        "_step_sources": {},            # Stores actual source details per step
        
        # Phase 3: Generative UI Fields
        "blocks": [],
        "detected_intent": None,
        "block_strategy": [],
        "block_generation_context": {},
        
        # Tracing
        "trace": ["Received user query"],
    }

    final_state = orchestrator.invoke(initial_state)

    if final_state["validated"] is False:
        final_state["answer"] = (
            "I couldn’t find a reliable answer in documents or on the web."
        )

    # 🚀 OPTIMIZATION: Skip block generation - Frontend handles rendering
    # This was taking 2.9 minutes! Now the backend just returns answer + intent.
    # Frontend will parse content based on detected_intent
    
    logger.info(f"\n{'='*80}")
    logger.info(f"🎁 RESPONSE READY (🚀 Fast - No block generation)")
    logger.info(f"  - Intent: {final_state.get('detected_intent')}")
    logger.info(f"  - Answer: {len(final_state.get('answer', ''))} chars")
    logger.info(f"  - Sources: {len(final_state.get('sources', []))}")
    logger.info(f"{'='*80}\n")

    return {
        "answer": final_state["answer"],
        "sources": final_state["sources"],
        "detected_intent": final_state.get("detected_intent"),
        "blocks": final_state.get("blocks", []),
        "trace": final_state.get("trace", []),
    }

