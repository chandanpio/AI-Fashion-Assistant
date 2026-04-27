# 🚀 AI Fashion Assistant - Orchestrator V2 Implementation Plan

**Project Goal**: Complete orchestrator redesign from multi-path (12+ nodes) to hybrid clean architecture (3 paths) with streaming + standardized response format.

**Timeline**: 20-25 hours total | **Status**: Ready to implement

---

## 📊 EXECUTIVE SUMMARY

### Current State (Problematic)
- ❌ 12+ overlapping node paths
- ❌ Ad-hoc response format (mixed markdown + blocks)
- ❌ No real-time feedback (user waits entire duration)
- ❌ Manual formatting (regex table fixes, list conversions)
- ❌ Inconsistent state management
- ❌ Hard to extend for new scenarios

### Target State (Clean)
- ✅ 3 clean paths (Simple → LLM, Complex → Planner, Streaming)
- ✅ Standardized JSON response with `content_data` per intent
- ✅ Real-time SSE streaming (user sees progress)
- ✅ LLM handles formatting (remove regex hacks)
- ✅ Type-safe state management
- ✅ Extensible design (add intents without code changes)

### Key Improvements
| Metric | Before | After | Impact |
|--------|--------|-------|--------|
| Response Paths | 12+ | 3 | 75% simpler |
| LLM Calls (Simple) | 2 | 1 | 50% faster |
| User Wait Perception | 20s (static) | 20s (progressive) | 50% better UX |
| Code Complexity | High | Low | Easier maintenance |
| Extensibility | Hard | Easy | New intents in 30min |

---

## 🏗️ PHASE 1: FOUNDATION (4-6 hours)

### 1.1 State Management Redesign
**Files to Create/Update:**
- `backend/orchestrator/state.py` - NEW type definitions

**Changes:**
```python
class OrchestratorState(TypedDict):
    # Query
    user_id: str
    query: str
    
    # Execution
    execution_type: Literal["simple", "complex"]  # NEW: Binary classification
    detected_intent: str  # weather, comparison, calculation, etc.
    
    # Simple path only
    answer: str
    sources: list[dict]
    
    # Complex path only
    plan: list[dict]
    steps: list[dict]
    iteration: int
    max_iterations: int
    
    # Response formatting (NEW)
    content_data: dict  # {weather: {...}, table: {...}, etc}
    
    # Streaming (NEW)
    streaming_events: list[dict]
    
    # Metadata (NEW)
    answer_confidence: float
    confidence_reasoning: str
    
    # Legacy (phase out)
    trace: list[str]
    blocks: list[dict]
    validated: bool
```

**Estimated Time**: 1.5 hours

---

### 1.2 Response Format Types
**Files to Create:**
- `backend/orchestrator/schemas.py` - NEW response type definitions

**Contents:**
```python
from typing import Union, Literal
from pydantic import BaseModel

class WeatherData(BaseModel):
    type: Literal["weather"]
    location: str
    current: dict
    forecast: list[dict]
    outfit_suggestion: dict

class TableData(BaseModel):
    type: Literal["table"]
    title: str
    headers: list[str]
    rows: list[dict]
    insights: list[str]

class CalculationData(BaseModel):
    type: Literal["calculation"]
    expression: str
    steps: list[dict]
    result: dict

class ProductListData(BaseModel):
    type: Literal["product_list"]
    category: str
    products: list[dict]
    filters_applied: dict

class ImageGalleryData(BaseModel):
    type: Literal["image_gallery"]
    title: str
    images: list[dict]

class ProcessData(BaseModel):
    type: Literal["process"]
    title: str
    steps: list[dict]
    difficulty: str
    duration_total: str

class ContentData(BaseModel):
    weather: Optional[WeatherData] = None
    table: Optional[TableData] = None
    calculation: Optional[CalculationData] = None
    product_list: Optional[ProductListData] = None
    image_gallery: Optional[ImageGalleryData] = None
    process: Optional[ProcessData] = None

class OrchestratorResponse(BaseModel):
    answer: str
    detected_intent: str
    content_data: ContentData
    sources: list[dict]
    metadata: dict  # response_time_ms, confidence, used_tools, etc
    trace: list[str]
```

**Estimated Time**: 1.5 hours

---

### 1.3 Streaming Event Types
**Files to Create:**
- `backend/orchestrator/streaming.py` - NEW event definitions + helpers

**Contents:**
```python
from enum import Enum
from datetime import datetime
import json

class StreamEventType(str, Enum):
    QUERY_RECEIVED = "query_received"
    DETECTOR_COMPLETE = "detector_complete"
    PLANNER_START = "planner_start"
    PLANNER_COMPLETE = "planner_complete"
    EXECUTOR_STEP_START = "executor_step_start"
    EXECUTOR_STEP_COMPLETE = "executor_step_complete"
    AGGREGATOR_START = "aggregator_start"
    AGGREGATOR_PROGRESS = "aggregator_progress"
    AGGREGATOR_COMPLETE = "aggregator_complete"
    VALIDATOR_START = "validator_start"
    VALIDATOR_COMPLETE = "validator_complete"
    RESPONSE_COMPLETE = "response_complete"
    ERROR = "error"

class StreamEvent:
    def __init__(self, event_type: StreamEventType, data: dict):
        self.type = event_type.value
        self.timestamp = datetime.now().isoformat()
        self.data = data
    
    def to_sse(self) -> str:
        """Convert to Server-Sent Events format"""
        event_data = {
            "type": self.type,
            "timestamp": self.timestamp,
            "data": self.data
        }
        return f"data: {json.dumps(event_data)}\n\n"

# Helper functions
def create_event(event_type: StreamEventType, data: dict) -> str:
    return StreamEvent(event_type, data).to_sse()
```

**Estimated Time**: 1 hour

---

### 1.4 Project Structure Cleanup
**Files to Delete:**
```
backend/orchestrator/nodes/enhanced_greeting.py
backend/orchestrator/nodes/calculator.py          (logic moved to detector/aggregator)
backend/orchestrator/nodes/direct_llm.py          (merged into detector)
backend/orchestrator/nodes/simple_query.py        (logic moved to detector)
backend/orchestrator/nodes/intent.py              (legacy, unreachable)
backend/orchestrator/nodes/rag.py                 (executor handles via tools)
backend/orchestrator/nodes/llm_fallback.py        (executor handles via tools)
backend/orchestrator/nodes/weather_handler.py     (moved to executor tool)
backend/orchestrator/nodes/greet.py               (merged into detector)
backend/orchestrator/nodes/llm_response.py        (merged into detector)
```

**Files to Keep:**
```
backend/orchestrator/nodes/detector.py            (UPDATED)
backend/orchestrator/nodes/planner.py             (KEEP, minor updates)
backend/orchestrator/nodes/executor.py            (KEEP, add streaming)
backend/orchestrator/nodes/aggregator.py          (UPDATED, add confidence)
backend/orchestrator/nodes/validator.py           (KEEP, add confidence)
backend/orchestrator/nodes/formatter.py           (NEW)
```

**Estimated Time**: 30 min

---

**Phase 1 Total**: 4-5.5 hours

---

## 🎯 PHASE 2: BACKEND CORE (6-8 hours)

### 2.1 Orchestrator Graph Refactor
**File**: `backend/orchestrator/orchestrator.py`

**Changes:**
1. Remove all old node imports
2. Simplify to new nodes only:
   - detector
   - planner
   - executor
   - aggregator
   - validator
   - formatter

3. Rewrite graph:
```
detector →
├─ (simple) → formatter → END
└─ (complex) → planner → executor → aggregator → validator
                                                      ├─ (high conf) → formatter → END
                                                      └─ (low conf) → retry planner
```

4. Remove old routing functions:
   - `route_by_intent` (old multi-path)
   - `route_after_intent` (legacy)
   - `route_simple_query` (obsolete)

5. Add new routing functions:
   - `route_after_detector` (simple/complex)
   - `route_after_aggregator` (confidence-based early exit)
   - `route_after_validation` (keep existing, minor tweaks)

6. Update `handle_query()`:
   - New state initialization
   - Remove old fields
   - Add streaming event collection

**Estimated Time**: 2 hours

---

### 2.2 Enhanced Detector Node
**File**: `backend/orchestrator/nodes/detector.py` (REWRITE)

**Changes:**
```python
async def detector_node(state: OrchestratorState):
    """
    Enhanced detector: Classify + Generate Answer for Simple Queries
    
    Returns:
    - execution_type: "simple" or "complex"
    - detected_intent: weather, greeting, calculation, comparison, etc.
    - answer: Generated answer (if simple)
    - content_data: Structured data (if simple)
    """
    
    # 1. LLM-based classification + answer generation (single call)
    # Prompt: "Is this simple? If yes, answer it. Format as JSON."
    
    # 2. Parse response:
    # {
    #     "execution_type": "simple|complex",
    #     "detected_intent": "weather|greeting|etc",
    #     "answer": "...",
    #     "content_data": {...}  // if simple
    # }
    
    # 3. For SIMPLE queries: Populate content_data
    #    - If weather: Extract location, temp, forecast
    #    - If greeting: Simple structure
    #    - If calculation: Parse math structure
    
    # 4. For COMPLEX queries: Just classification, no answer
    
    return {
        "execution_type": "simple" or "complex",
        "detected_intent": intent,
        "answer": answer_if_simple,
        "content_data": content_if_simple
    }
```

**Key Differences**:
- ✅ Single LLM call (not two)
- ✅ Generates answer for simple queries
- ✅ Populates content_data
- ✅ No manual markdown formatting

**Estimated Time**: 2 hours

---

### 2.3 Updated Aggregator Node
**File**: `backend/orchestrator/nodes/aggregator.py` (UPDATE)

**Changes:**
```python
async def aggregator_node(state: OrchestratorState):
    """
    Synthesize multi-step results + assess confidence
    
    Returns:
    - answer: LLM-formatted markdown (LLM handles all formatting)
    - detected_intent: Refined from steps
    - content_data: Structured JSON per intent
    - answer_confidence: 0.0-1.0 for early exit decision
    """
    
    # 1. Aggregate steps (existing logic, remove regex formatting)
    # 2. LLM synthesizes (ask for markdown + confidence JSON)
    # 3. Parse response:
    # {
    #     "answer": "markdown...",
    #     "detected_intent": "comparison",
    #     "confidence": 0.92,
    #     "confidence_reasoning": "..."
    # }
    # 4. Build content_data from answer + detected_intent
    #    - If comparison: Parse answer → table JSON
    #    - If calculation: Extract steps → calculation JSON
    #    - etc.
    
    return {
        "answer": markdown_answer,
        "detected_intent": refined_intent,
        "content_data": structured_json,
        "answer_confidence": confidence_score
    }
```

**Key Changes**:
- ❌ Remove regex formatting (tables, lists, etc.)
- ✅ LLM handles all markdown
- ✅ Add confidence scoring
- ✅ Build structured content_data
- ✅ Support early exit pattern

**Estimated Time**: 1.5 hours

---

### 2.4 New Formatter Node
**File**: `backend/orchestrator/nodes/formatter.py` (CREATE NEW)

**Contents:**
```python
async def formatter_node(state: OrchestratorState):
    """
    Final response formatting and validation.
    
    Responsibilities:
    1. Validate response structure
    2. Ensure sources match content_data
    3. Add metadata
    4. Prepare for streaming
    """
    
    return {
        "answer": state["answer"],
        "detected_intent": state["detected_intent"],
        "content_data": state.get("content_data", {}),
        "sources": state["sources"],
        "metadata": {
            "confidence": state.get("answer_confidence", 0.0),
            "response_time_ms": elapsed_time(),
            "used_tools": extract_used_tools(state),
            "iterations": state.get("iteration", 0)
        },
        "trace": state["trace"]
    }
```

**Estimated Time**: 1 hour

---

### 2.5 Streaming Integration
**Files to Create/Update:**
- `backend/api/routes/chat.py` (NEW streaming endpoint)
- `backend/orchestrator/streaming_helpers.py` (NEW helper functions)

**Changes:**
1. Create `/api/chat/stream` endpoint (FastAPI)
2. Add SSE event streaming
3. Wrap each node to emit streaming events
4. Stream partial aggregator response (chunk by chunk)
5. Collect streaming events in state

**Endpoint**:
```python
@router.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    async def event_generator():
        try:
            state = init_state(request.query)
            
            # Detector
            yield create_event("query_received", {...})
            detector_result = await stream_detector(state)
            yield detector_result
            
            if state["execution_type"] == "simple":
                yield create_event("response_complete", {...})
            else:
                # Complex path - stream each step
                ...
        except Exception as e:
            yield create_event("error", {"message": str(e)})
    
    return StreamingResponse(event_generator(), media_type="text/event-stream")
```

**Estimated Time**: 2.5 hours

---

### 2.6 Enhanced Calculator Node
**File**: `backend/orchestrator/nodes/calculator.py` (UPDATE)

**Changes:**
```python
def calculator_node(state):
    """
    Enhanced math handling.
    
    Returns:
    - answer: LLM formatted (can include steps)
    - content_data with calculation structure:
      {
          "calculation": {
              "expression": "...",
              "steps": [...],
              "result": {...}
          }
      }
    """
    # 1. Use LLM for calculation (flexible, not just eval)
    # 2. Parse response
    # 3. Build content_data with steps
    
    return {
        "answer": formatted_answer,
        "content_data": {"calculation": {...}}
    }
```

**Estimated Time**: 1 hour

---

### 2.7 Enhanced Weather Node
**File**: `backend/orchestrator/nodes/weather.py` (UPDATE)

**Changes:**
```python
async def weather_handler_node(state):
    """
    Enhanced weather handler with structured output.
    
    Returns:
    - answer: LLM generated (outfit suggestion + forecast)
    - content_data with weather structure:
      {
          "weather": {
              "location": "...",
              "current": {...},
              "forecast": [...],
              "outfit_suggestion": {...}
          }
      }
    """
    # 1. Fetch weather data (keep existing)
    # 2. Use LLM to generate outfit suggestion
    # 3. Build weather content_data JSON
    # 4. LLM generates answer markdown
    
    return {
        "answer": markdown_answer,
        "content_data": {"weather": {...}}
    }
```

**Estimated Time**: 1.5 hours

---

### 2.8 Enhanced Weardoor Node
**File**: `backend/orchestrator/nodes/weardoor.py` (CREATE/UPDATE)

**Changes:**
```python
async def weardoor_node(state):
    """
    Product recommendation engine.
    
    Returns:
    - answer: LLM generated recommendations
    - content_data with product_list:
      {
          "product_list": {
              "category": "...",
              "products": [
                  {
                      "id": "...",
                      "name": "...",
                      "price": {...},
                      "image": "...",
                      "rating": 4.8,
                      ...
                  }
              ],
              "filters_applied": {...}
          }
      }
    """
    # 1. Query product database
    # 2. Filter based on query intent
    # 3. LLM generates description
    # 4. Build product_list content_data
    
    return {
        "answer": markdown_answer,
        "content_data": {"product_list": {...}}
    }
```

**Estimated Time**: 1.5 hours

---

**Phase 2 Total**: 6-8 hours

---

## 🎨 PHASE 3: FRONTEND (4-5 hours)

### 3.1 Streaming Hook
**File**: `frontend/src/hooks/useStreamingChat.ts` (CREATE NEW)

**Contents:**
```typescript
export function useStreamingChat() {
    const [events, setEvents] = useState<StreamEvent[]>([]);
    const [currentStep, setCurrentStep] = useState("");
    const [plan, setPlan] = useState<PlanStep[]>([]);
    const [partialAnswer, setPartialAnswer] = useState("");
    const [contentData, setContentData] = useState(null);
    const [isStreaming, setIsStreaming] = useState(false);

    const startStream = async (query: string) => {
        // Parse SSE stream
        // Update state on each event
        // Call handlers per event type
    };

    const handleStreamEvent = (event: StreamEvent) => {
        // Handle: query_received, detector_complete, planner_complete
        // executor_step_start, executor_step_complete, aggregator_progress
        // aggregator_complete, validator_complete, response_complete, error
    };

    return { startStream, events, currentStep, plan, partialAnswer, contentData, isStreaming };
}
```

**Estimated Time**: 1.5 hours

---

### 3.2 Chat Interface Component
**File**: `frontend/src/components/ChatInterface.tsx` (UPDATE)

**Changes:**
1. Use `useStreamingChat` hook
2. Display progress steps in real-time
3. Show plan visualization
4. Render partial answer as it generates
5. Render structured content (weather, table, etc.) as it arrives

**Estimated Time**: 1.5 hours

---

### 3.3 Content Renderers
**Files to Create:**
- `frontend/src/components/renderers/WeatherCard.tsx`
- `frontend/src/components/renderers/TableComponent.tsx`
- `frontend/src/components/renderers/CalculationCard.tsx`
- `frontend/src/components/renderers/ProductGrid.tsx`
- `frontend/src/components/renderers/ImageGallery.tsx`
- `frontend/src/components/renderers/ProcessGuide.tsx`

**Each Component:**
```typescript
export function WeatherCard({ data }: { data: WeatherData }) {
    return (
        <div className="weather-card">
            <h2>{data.location}</h2>
            <div className="current">
                <span>{data.current.temperature}°C</span>
                <span>{data.current.condition}</span>
            </div>
            <div className="forecast">
                {data.forecast.map(day => (
                    <div key={day.date}>
                        {day.date}: {day.condition}
                    </div>
                ))}
            </div>
            <div className="suggestion">
                {data.outfit_suggestion.reason}
                <ul>
                    {data.outfit_suggestion.items.map(item => (
                        <li key={item}>{item}</li>
                    ))}
                </ul>
            </div>
        </div>
    );
}
```

**Estimated Time**: 1.5 hours

---

### 3.4 Smart Response Renderer
**File**: `frontend/src/components/ResponseRenderer.tsx` (CREATE)

**Logic:**
```typescript
export function ResponseRenderer({ response }: { response: OrchestratorResponse }) {
    const { answer, detected_intent, content_data } = response;

    return (
        <div>
            {/* Render appropriate component based on intent */}
            {detected_intent === "weather" && <WeatherCard data={content_data.weather} />}
            {detected_intent === "comparison" && <TableComponent data={content_data.table} />}
            {detected_intent === "calculation" && <CalculationCard data={content_data.calculation} />}
            {detected_intent === "weardoor" && <ProductGrid data={content_data.product_list} />}
            
            {/* Fallback to markdown */}
            <MarkdownRenderer content={answer} />
        </div>
    );
}
```

**Estimated Time**: 1 hour

---

**Phase 3 Total**: 4-5 hours

---

## 🔗 PHASE 4: INTEGRATION & TESTING (3-4 hours)

### 4.1 End-to-End Testing
**Test Scenarios:**

1. **Simple Query Path**
   - [ ] Greeting: "Hello" → Detector → Formatter → END (1 LLM call)
   - [ ] Weather: "Weather in Bhubaneswar" → Detector + handler → END
   - [ ] Calculation: "What is 25% of 200" → Detector → Formatter → END
   - [ ] Verify streaming events emitted
   - [ ] Verify content_data populated
   - [ ] Verify response time < 2s

2. **Complex Query Path**
   - [ ] Comparison: "Compare wool vs leather coats" → Full pipeline
   - [ ] Multi-step: Query requiring 3+ steps
   - [ ] Verify plan visualization works
   - [ ] Verify executor steps stream
   - [ ] Verify confidence scoring works
   - [ ] Verify early exit (high confidence)
   - [ ] Verify retry (low confidence)
   - [ ] Verify response time ~10-15s

3. **Streaming**
   - [ ] Connect to `/api/chat/stream` endpoint
   - [ ] Verify SSE events arrive in order
   - [ ] Verify partial answer renders progressively
   - [ ] Verify structured content renders when ready
   - [ ] Verify connection closes cleanly
   - [ ] Verify error handling (500, timeout, etc.)

4. **Content Rendering**
   - [ ] Weather card renders all fields
   - [ ] Table component handles large tables
   - [ ] Calculation shows steps + result
   - [ ] Product grid displays images + prices
   - [ ] Markdown fallback works

5. **Confidence Scoring**
   - [ ] High confidence (>0.85) skips validator
   - [ ] Low confidence (<0.85) runs validator
   - [ ] Validator triggers retry on failure
   - [ ] Metadata includes confidence in response

**Estimated Time**: 1.5 hours

---

### 4.2 Performance Optimization
**Tasks:**
1. Profile node execution times
2. Optimize detector LLM prompt
3. Cache common queries
4. Optimize streaming event frequency
5. Frontend: Debounce rapid re-renders

**Estimated Time**: 1 hour

---

### 4.3 Documentation
**Files to Create:**
- `ORCHESTRATOR_V2_ARCHITECTURE.md` - Overview
- `STREAMING_IMPLEMENTATION.md` - Details
- `RESPONSE_FORMAT_GUIDE.md` - Schema reference
- `MIGRATION_GUIDE.md` - From V1 to V2

**Estimated Time**: 30 min

---

### 4.4 Cleanup & Polish
**Tasks:**
1. Delete old node files
2. Update imports everywhere
3. Remove old comments/code
4. Ensure no unused imports
5. Code formatting/linting

**Estimated Time**: 30 min

---

**Phase 4 Total**: 3-4 hours

---

## 📝 IMPLEMENTATION CHECKLIST

### Phase 1: Foundation
- [ ] 1.1 - Create new state types (`state.py`)
- [ ] 1.2 - Create response schemas (`schemas.py`)
- [ ] 1.3 - Create streaming event types (`streaming.py`)
- [ ] 1.4 - Delete deprecated node files

### Phase 2: Backend Core
- [ ] 2.1 - Refactor orchestrator graph (`orchestrator.py`)
- [ ] 2.2 - Rewrite detector node (`detector.py`)
- [ ] 2.3 - Update aggregator node (`aggregator.py`)
- [ ] 2.4 - Create formatter node (`formatter.py`)
- [ ] 2.5 - Add streaming endpoint + helpers
- [ ] 2.6 - Update calculator node
- [ ] 2.7 - Update weather node
- [ ] 2.8 - Update weardoor node

### Phase 3: Frontend
- [ ] 3.1 - Create streaming hook
- [ ] 3.2 - Update ChatInterface component
- [ ] 3.3 - Create content renderers (6 files)
- [ ] 3.4 - Create smart ResponseRenderer

### Phase 4: Integration
- [ ] 4.1 - E2E testing (5 scenarios)
- [ ] 4.2 - Performance optimization
- [ ] 4.3 - Documentation
- [ ] 4.4 - Cleanup & polish

---

## 🎯 DEPENDENCIES & ORDER

**Critical Path** (must do in order):
1. Phase 1.1-1.3 (types must be defined first)
2. Phase 2.1 (graph structure)
3. Phase 2.2-2.4 (core nodes)
4. Phase 2.5 (streaming)
5. Phase 2.6-2.8 (enhanced nodes)
6. Phase 3.1-3.2 (frontend can run in parallel with 2.6-2.8)
7. Phase 4 (final integration)

**Parallelizable**:
- Phase 2.6-2.8 can run in parallel with each other
- Phase 3 can start once Phase 2.1 is done (use mock nodes)

---

## 🚀 SUCCESS CRITERIA

- [ ] Simple queries complete in < 2s
- [ ] Complex queries stream progress in real-time
- [ ] All response types have structured `content_data`
- [ ] Frontend renders each intent type with appropriate component
- [ ] No regex formatting hacks (LLM handles markdown)
- [ ] Confidence-based early exit works (skip validator for high-conf)
- [ ] Streaming events arrive in correct order
- [ ] Graph has only 3 paths (not 12+)
- [ ] All old nodes deleted
- [ ] Zero breaking changes to API contract

---

## 📊 EFFORT BREAKDOWN

| Phase | Hours | % | Start Date | End Date |
|-------|-------|---|-----------|----------|
| Phase 1 | 4-5.5 | 20% | Day 1 | Day 1 |
| Phase 2 | 6-8 | 35% | Day 1-2 | Day 2 |
| Phase 3 | 4-5 | 25% | Day 2 | Day 3 |
| Phase 4 | 3-4 | 15% | Day 3 | Day 3 |
| **TOTAL** | **20-25** | **100%** | | |

**Recommended Pace**: 6-8 hours/day = 3 days to production-ready

---

## 🔄 ROLLBACK PLAN

If issues arise:
1. All changes on `optimise_orchestrator` branch
2. Main branch untouched
3. Can rollback: `git reset --hard main`
4. Staged rollout: Keep both versions, route % of traffic

---

## 📞 DECISION POINTS

**Before starting each phase, confirm:**
1. Phase 1 - Types defined correctly?
2. Phase 2 - Graph structure validated?
3. Phase 3 - Streaming events format accepted?
4. Phase 4 - Performance targets realistic?

---

**Generated**: 19 April 2026
**Project**: AI Fashion Assistant - Orchestrator V2
**Status**: 🟢 Ready to Implement
