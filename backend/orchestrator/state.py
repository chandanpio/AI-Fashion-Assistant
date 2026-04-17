from typing import TypedDict, List, Optional, Dict


class OrchestratorState(TypedDict):
    # ===== Core Fields =====
    user_id: str
    query: str
    answer: Optional[str]
    sources: List[dict]
    
    # ===== Legacy Fields (Maintained) =====
    intent: Optional[str]         # "knowledge" | "wear" | deprecated
    candidate_source: str | None  # "rag" | "web" | deprecated
    rag_supported: Optional[bool]
    validated: bool | None
    
    # ===== NEW: Tool-Based Planning Fields =====
    plan: List[Dict]              # [{tool: str, input: str, reason: str}, ...]
    steps: List[Dict]             # [{tool: str, input: str, result: str, reason: str}, ...]
    iteration: int                # Current retry attempt (0, 1, 2...)
    max_iterations: int           # Max retry attempts (default: 3)
    execution_mode: str           # "simple" | "multi_step" | None
    lightweight_detected: str     # "greeting" | "faq" | "other" | None
    query_complexity: str         # "trivial" | "simple" | "complex" | "very_complex"
    answer_confidence: float      # 0.0-1.0 confidence score (for early exit)
    tool_sources: Dict[int, str]  # Maps step index to tool name for attribution
    
    # ===== NEW: Phase 3 Generative UI Fields =====
    blocks: List[Dict]            # Blocks generated for this response
    detected_intent: Optional[str]  # "greeting" | "comparison" | "visual" | etc
    block_strategy: List[str]      # ["comparison", "table", "sources"]
    block_generation_context: Dict  # Extra data for block generation
    
    # ===== Data Context for Frontend Rendering =====
    data_type: Optional[str]      # "weather" | "comparison" | etc - signals frontend what to render
    _weather_data: Optional[Dict] # Weather JSON data for frontend WeatherCard component
    _forecast_days: Optional[List[Dict]]  # 7-day forecast data for weather card
    _step_sources: Dict[int, List]  # Maps step index to sources for attribution
    
    # ===== Tracing & Debugging =====
    trace: List[str]
