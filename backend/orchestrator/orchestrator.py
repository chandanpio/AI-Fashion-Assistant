from langgraph.graph import StateGraph, END
from orchestrator.state import OrchestratorState
from orchestrator.validator import route_after_intent, route_after_validation
from orchestrator.nodes import (intent_node, rag_node, validate_final_answer_node,
                               llm_fallback_node, weardoor_node, greet_user, llm_response_node,
                               detector_node, simple_query_node, planner_node, 
                               executor_node, aggregator_node, enhanced_greeting_node,
                               weather_handler_node, calculator_node, direct_llm_node)
from orchestrator.ui.builder import build_ui_blocks


# class Orchestrator:
#     def __init__(self):
#         # self.llm = get_llm()
#         # self.retriever = get_retriever()
#         # self.rag_chain = build_rag_chain(self.llm, self.retriever)
#         self.rag_chain = get_rag_chain()

#     def handle_query(self, user_id: str, query: str):
#         trace = DecisionTrace()

#         trace.add("Received user query")

#         intent = detect_intent(query)
#         trace.add(f"Detected intent: {intent.type}")

#         if intent.type == "wear":
#             trace.add("Routing to WearDoor (not implemented yet)")
#             return {
#                 "answer": "WearDoor suggestions will be added soon.",
#                 "blocks": [trace.to_ui_block()]
#             }

#         # Default: Knowledge flow
#         trace.add("Routing to document knowledge search")

#         result = self.rag_chain.run(query)
#         answer = result["answer"]
#         docs = result["context"]


#         if docs and is_supported_answer(answer):
#             trace.add("Found relevant information in uploaded documents")
#             return {
#                 "answer": answer,
#                 "sources": [
#                     {
#                         "source": doc.metadata.get("source", "unknown"),
#                         "page": doc.metadata.get("page")
#                     }
#                     for doc in docs
#                 ],
#                 "blocks": [trace.to_ui_block()]
#             }

#         trace.add("No sufficient information found in uploaded documents")

#         return {
#             "answer": "Information not found in documents. Web search will be used next.",
#             "blocks": [trace.to_ui_block()]
#         }


def build_orchestrator():
    graph = StateGraph(OrchestratorState)

    # ===== ADD NODES =====
    
    # Phase 0: Simple Handlers
    graph.add_node("enhanced_greeting", enhanced_greeting_node)
    graph.add_node("weather_handler", weather_handler_node)
    
    # Phase 1: Intent-Based Direct Execution (NEW)
    graph.add_node("calculator", calculator_node)
    graph.add_node("direct_llm", direct_llm_node)
    
    # Phase 1 & 2: Tool-Based Agentic Nodes
    graph.add_node("detector", detector_node)
    graph.add_node("simple_query", simple_query_node)
    graph.add_node("planner", planner_node)
    graph.add_node("executor", executor_node)
    graph.add_node("aggregator", aggregator_node)
    
    # Legacy Single-Step Nodes (maintained for backward compatibility)
    graph.add_node("intent", intent_node)
    graph.add_node("greet", greet_user)
    graph.add_node("rag", rag_node)
    # CHANGED: Use LLM fallback instead of web search (DuckDuckGo was unreliable)
    graph.add_node("llm_fallback", llm_fallback_node)
    graph.add_node("wear", weardoor_node)
    graph.add_node("validate", validate_final_answer_node)
    graph.add_node("llm", llm_response_node)

    # ===== ENTRY POINT: DETECTOR FLOW =====
    graph.set_entry_point("detector")

    # ===== PHASE 1: INTENT-BASED ROUTING (NEW) =====
    def route_by_intent(state):
        """
        PHASE 1: Intent-driven routing for optimal execution path.
        
        Routes queries based on detected intent instead of just execution_mode.
        This enables:
        - Direct calculator for math (no planner overhead)
        - Direct LLM for explanations (no RAG overhead)
        - Optimized paths for specific intents
        
        Priority:
        1. Specific intents (greeting, weather, calculation) → Direct handlers
        2. Simple queries (FAQ) → simple_query path
        3. Complex queries → planner path
        """
        intent = state.get("detected_intent")
        execution_mode = state.get("execution_mode")
        query_type = state.get("lightweight_detected")
        
        # Log routing decision for debugging
        from loguru import logger
        logger.info(f"\n{'='*80}")
        logger.info(f"🔀 ROUTING DECISION")
        logger.info(f"  Intent: {intent}")
        logger.info(f"  Execution mode: {execution_mode}")
        logger.info(f"  Query type: {query_type}")
        
        # Priority 1: Greetings (instant response)
        if query_type == "greeting":
            logger.info(f"  → Route: enhanced_greeting (greeting detected)")
            logger.info(f"{'='*80}\n")
            return "enhanced_greeting"
        
        # Priority 2: Weather (route to planner - LLM will decompose and use weather_search tool)
        # Changed: Weather queries now use the planner + executor with weather_search tool
        # This removes hardcoded city extraction and lets LLM handle it dynamically
        if query_type == "weather":
            logger.info(f"  → Route: planner (weather query - LLM will use weather_search tool)")
            logger.info(f"{'='*80}\n")
            return "planner"
        
        # Priority 3: Calculation (direct calculator, no planning)
        if intent == "calculation":
            logger.info(f"  → Route: calculator (calculation intent)")
            logger.info(f"{'='*80}\n")
            return "calculator"
        
        # Priority 4: Explanation/factual (direct LLM, skip RAG for general knowledge)
        # Note: Only use direct_llm if execution_mode is simple or intent is explicitly explanation
        # For complex explanation queries that might need documents, use planner
        if intent == "explanation" and execution_mode == "simple":
            logger.info(f"  → Route: direct_llm (simple explanation)")
            logger.info(f"{'='*80}\n")
            return "direct_llm"
        
        # Priority 5: Simple queries (FAQ with single RAG step)
        if execution_mode == "simple":
            logger.info(f"  → Route: simple_query (simple execution mode)")
            logger.info(f"{'='*80}\n")
            return "simple_query"
        
        # Priority 6: Complex queries (multi-step planning)
        # This includes: comparison, visual, process, data, analytics, etc.
        logger.info(f"  → Route: planner (complex query, multi-step)")
        logger.info(f"{'='*80}\n")
        return "planner"
    
    # Apply intent-based routing
    graph.add_conditional_edges(
        "detector",
        route_by_intent,
        {
            "enhanced_greeting": "enhanced_greeting",
            "weather_handler": "weather_handler",
            "calculator": "calculator",
            "direct_llm": "direct_llm",
            "simple_query": "simple_query",
            "planner": "planner",
        },
    )

    # ===== SIMPLE QUERY PATH =====
    # OPTIMIZED: Route based on query type
    # - Greetings: simple_query → enhanced_greeting → END
    # - Weather: simple_query → weather_handler → END
    # - FAQs: simple_query → executor (1-step search)
    def route_simple_query(state):
        query_type = state.get("lightweight_detected")
        if query_type == "greeting":
            return "enhanced_greeting"
        elif query_type == "weather":
            return "weather_handler"
        elif state.get("plan"):
            return "executor"  # FAQ has plan
        else:
            return "end"
    
    graph.add_conditional_edges(
        "simple_query",
        route_simple_query,
        {
            "enhanced_greeting": "enhanced_greeting",
            "weather_handler": "weather_handler",
            "executor": "executor",
            "end": END,
        },
    )

    # ===== COMPLEX QUERY PATH (TOOL-BASED) =====
    # Planner → Executor
    graph.add_edge("planner", "executor")
    
    # Executor → Aggregator (always aggregate multi-step results)
    graph.add_edge("executor", "aggregator")
    
    # Aggregator → Validator (validate synthesized answer)
    graph.add_edge("aggregator", "validate")
    
    # Validator with retry logic
    graph.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "done": END,
            "retry_planner": "planner",  # Retry: Go back to planner with new strategy
        }
    )
    
    # ===== PHASE 1: DIRECT EXECUTION PATHS (NEW) =====
    # Direct nodes end immediately (no validation needed for deterministic results)
    graph.add_edge("calculator", END)
    graph.add_edge("direct_llm", END)

    # ===== LEGACY PATHS (kept for now, will be deprecated) =====
    # Intent routing (deprecated after Phase 2)
    graph.add_conditional_edges(
        "intent",
        route_after_intent,
        {
            "greet": "greet",
            "knowledge": "rag",
            "wear": "wear",
            "llm": "llm",
        },
    )

    # After RAG: CHANGED - Route to LLM fallback instead of web search
    # Phase 0 handlers end immediately
    graph.add_edge("enhanced_greeting", END)
    graph.add_edge("weather_handler", END)

    graph.add_conditional_edges(
        "rag",
        lambda state: "validate" if state.get("candidate_source") == "rag" else "llm_fallback",
        {
            "validate": "validate",
            "llm_fallback": "llm_fallback",
        },
    )

    # LLM fallback to validate (instead of web search)
    graph.add_edge("llm_fallback", "validate")

    # Final validation → END
    graph.add_edge("validate", END)

    # WearDoor path ends immediately
    graph.add_edge("wear", END)

    graph.add_edge("greet", END)

    graph.add_edge("llm", END)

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

