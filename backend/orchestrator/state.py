"""
Orchestrator State Definition (V2)

Hybrid architecture state with clean separation:
- SIMPLE path: Query → Detector → Formatter → Response
- COMPLEX path: Query → Planner → Executor → Aggregator → Validator → Formatter → Response
- STREAMING: Events emitted at each stage for real-time frontend updates
"""

from typing import TypedDict, List, Optional, Dict, Literal, Any


class OrchestratorState(TypedDict, total=False):
    """
    Unified state for orchestrator pipeline.
    Uses total=False to allow partial state updates.
    """
    
    # ===== CORE QUERY FIELDS =====
    user_id: str                          # User identifier
    query: str                            # Original user query
    query_id: str                         # Unique query identifier for tracking
    
    # ===== EXECUTION FLOW =====
    execution_type: Literal["simple", "complex"]  # Query classification
    iteration: int                        # Current retry iteration (0, 1, 2...)
    max_iterations: int                  # Max retries (default: 3)
    
    # ===== DETECTION & CLASSIFICATION =====
    detected_intent: str                 # weather, comparison, calculation, greeting, etc
    confidence_reasoning: Optional[str]  # Why confidence score is what it is
    
    # ===== SIMPLE PATH (Detector generates answer) =====
    answer: Optional[str]                # Final answer (markdown formatted)
    content_data: Dict[str, Any]        # Structured data per detected_intent
    sources: List[Dict]                 # Source attribution
    answer_confidence: float             # 0.0-1.0 answer confidence
    
    # ===== COMPLEX PATH (Multi-step) =====
    plan: List[Dict]                     # [{tool: str, input: str, reason: str}, ...]
    steps: List[Dict]                    # Executed steps with results
    tool_sources: Dict[int, str]         # Maps step index to tool name
    validated: Optional[bool]            # Final validation result
    
    # ===== STREAMING & EVENTS =====
    streaming_events: List[Dict]        # Collected SSE events for debugging
    
    # ===== LEGACY FIELDS (Phase out) =====
    query_complexity: Optional[str]      # "simple" | "complex" - kept for backward compat
    lightweight_detected: Optional[str]  # Kept for compatibility
    trace: List[str]                     # Processing trace for debugging
    blocks: List[Dict]                   # Legacy blocks (phase out)
    
    # ===== INTERNAL HELPERS (not in response) =====
    _step_sources: Dict[int, List]      # Maps step index to sources (internal)
    _weather_data: Optional[Dict]       # Weather JSON (internal)
    _forecast_days: Optional[List]      # Forecast data (internal)
