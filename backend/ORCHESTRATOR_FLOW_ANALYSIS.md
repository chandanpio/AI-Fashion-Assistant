# Orchestrator & Agent Flow Analysis

**Document Date:** April 16, 2026  
**Current LLM Provider:** Gemini (1.5-Flash)  
**Status:** 🟡 NEEDS REDESIGN - Intent routing issues identified

---

## Table of Contents

1. [Current Architecture](#current-architecture)
2. [Detailed Flow Breakdown](#detailed-flow-breakdown)
3. [Node Descriptions](#node-descriptions)
4. [Issues & Observations](#issues--observations)
5. [Problem Scenarios](#problem-scenarios)
6. [Recommendations](#recommendations)

---

## Current Architecture

### High-Level System Design

```
┌──────────────────────────────────────────────────────────┐
│                    RAG + AGENTIC SYSTEM                  │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ENTRY POINT: API (/query, /chat)                        │
│        ↓                                                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │         LANGGRAPH ORCHESTRATOR                   │    │
│  │  (Stateful workflow graph execution)             │    │
│  └─────────────────────────────────────────────────┘    │
│        ↓                                                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │      PHASE 1: QUERY ANALYSIS LAYER               │    │
│  │  ┌──────────────────────────────────────────┐   │    │
│  │  │ 1. DETECTOR NODE                        │   │    │
│  │  │    - Pattern matching (NO LLM)          │   │    │
│  │  │    - Detects: simple vs multi_step      │   │    │
│  │  │    - Identifies query intent            │   │    │
│  │  │    - Determines complexity              │   │    │
│  │  └──────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────┘    │
│        ↓                                                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │      PHASE 2: ROUTING DECISION                   │    │
│  │  ┌──────────────────────────────────────────┐   │    │
│  │  │ IF execution_mode == "simple"            │   │    │
│  │  │   → simple_query_node                    │   │    │
│  │  │     ├─ greeting → enhanced_greeting      │   │    │
│  │  │     ├─ weather → weather_handler         │   │    │
│  │  │     └─ faq → executor (1-step)           │   │    │
│  │  │                                          │   │    │
│  │  │ ELSE (execution_mode == "multi_step")    │   │    │
│  │  │   → planner_node (LLM-based planning)    │   │    │
│  │  └──────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────┘    │
│        ↓                                                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │      PHASE 3: EXECUTION LAYER                   │    │
│  │  ┌──────────────────────────────────────────┐   │    │
│  │  │ EXECUTOR NODE                           │   │    │
│  │  │ - Executes plan sequentially             │   │    │
│  │  │ - Tool invocation                        │   │    │
│  │  │ - Result substitution (< result_N >)     │   │    │
│  │  │ - Handles tool chaining                  │   │    │
│  │  └──────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────┘    │
│        ↓                                                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │      PHASE 4: SYNTHESIS & VALIDATION             │    │
│  │  ┌──────────────────────────────────────────┐   │    │
│  │  │ AGGREGATOR NODE                         │   │    │
│  │  │ - Combine multiple step results         │   │    │
│  │  │ - Synthesize final answer               │   │    │
│  │  │ - Prepare UI blocks                     │   │    │
│  │  └──────────────────────────────────────────┘   │    │
│  │        ↓                                         │    │
│  │  ┌──────────────────────────────────────────┐   │    │
│  │  │ VALIDATOR NODE                          │   │    │
│  │  │ - Confidence scoring                    │   │    │
│  │  │ - Answer validation                     │   │    │
│  │  │ - Retry logic (max 3-5 attempts)        │   │    │
│  │  └──────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────┘    │
│        ↓                                                 │
│  RESPONSE: {answer, sources, blocks, trace}             │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## Detailed Flow Breakdown

### Entry Point → Detector

```
User Query: "What is 2 + 4 and 6?"
       ↓
┌──────────────────────────────────────────────────────────┐
│ DETECTOR_NODE (nodes.py:470)                             │
│                                                          │
│ 1. detect_if_simple_query()                              │
│    - Check GREETING_PATTERNS                            │
│    - Check WEATHER_PATTERNS                             │
│    - Check FAQ_PATTERNS                                 │
│    - Returns: (is_simple, query_type)                   │
│    → "calculation" doesn't match any patterns            │
│    → Returns: (False, "other")                           │
│                                                          │
│ 2. get_query_complexity()                               │
│    - Analyzes: word count, length, patterns             │
│    → Returns: "complex" or "very_complex"               │
│                                                          │
│ 3. detect_query_intent()  ⭐ IMPORTANT                  │
│    - Checks INTENT_PATTERNS                             │
│    - Pattern: "calculate\b", "compute\b", etc.          │
│    → ✅ DETECTS: "calculation"                          │
│    → Stores in state["detected_intent"]                 │
│    ⚠️  BUT NOT USED FOR ROUTING!                        │
│                                                          │
│ 4. Decision:                                             │
│    state["execution_mode"] = "multi_step"               │
│    (because is_simple = False)                          │
│                                                          │
│ STATE AFTER DETECTOR:                                   │
│ {                                                        │
│   query: "What is 2 + 4 and 6?",                        │
│   lightweight_detected: "other",                        │
│   query_complexity: "complex",                          │
│   execution_mode: "multi_step",                         │
│   detected_intent: "calculation",  ← NOT USED           │
│   block_strategy: [...]                                 │
│ }                                                        │
└──────────────────────────────────────────────────────────┘
```

### Routing Decision

```
┌──────────────────────────────────────────────────────────┐
│ ROUTING LOGIC (orchestrator.py:91)                       │
│                                                          │
│ graph.add_conditional_edges(                             │
│     "detector",                                          │
│     lambda state: "simple_query"                         │
│         if state.get("execution_mode") == "simple"       │
│         else "planner",                                  │
│     {...}                                                │
│ )                                                        │
│                                                          │
│ Decision Tree:                                           │
│ ┌─ execution_mode == "simple"?                           │
│ │  ├─ YES → route to: "simple_query"                     │
│ │  │         → enhanced_greeting | weather_handler |    │
│ │  │         executor (1-step FAQs)                      │
│ │  │                                                     │
│ │  └─ NO → route to: "planner"   ← calculation goes here│
│ │                                                        │
│ ROUTING RESULT: "planner" (❌ WRONG!)                   │
│ Should be: Direct LLM call for math                      │
└──────────────────────────────────────────────────────────┘
```

### Planner Node (LLM-based)

```
┌──────────────────────────────────────────────────────────┐
│ PLANNER_NODE (nodes.py:612) - LLM CALL #1                │
│                                                          │
│ Input: "What is 2 + 4 and 6?"                            │
│                                                          │
│ Process:                                                 │
│ 1. Determine complexity:                                 │
│    - "complex" → 2-3 steps suggested                     │
│                                                          │
│ 2. Build planner prompt:                                 │
│    "You are an AI planner. Break down this complex       │
│     query into 2-3 executable steps.                     │
│                                                          │
│     Available tools: [rag_search, calculator,            │
│                       summarize, extract_info]           │
│                                                          │
│     Output ONLY valid JSON: [step1, step2, ...]          │
│                                                          │
│     Query: What is 2 + 4 and 6?"                        │
│                                                          │
│ 3. LLM generates plan:                                   │
│    [                                                     │
│      {                                                   │
│        "tool": "rag_search",  ← ❌ UNNECESSARY          │
│        "input": "2 + 4 + 6",                            │
│        "reason": "Search for calculation in docs"       │
│      },                                                  │
│      {                                                   │
│        "tool": "calculator",                             │
│        "input": "<result_1>",                            │
│        "reason": "Calculate the sum"                     │
│      }                                                   │
│    ]                                                     │
│                                                          │
│ Problem: Planner includes RAG for a math problem!        │
│ Better: Should be just calculator tool directly          │
└──────────────────────────────────────────────────────────┘
```

### Executor Node (Tool Execution)

```
┌──────────────────────────────────────────────────────────┐
│ EXECUTOR_NODE (nodes.py:772)                             │
│                                                          │
│ Execute Plan: [rag_search, calculator]                   │
│                                                          │
│ STEP 1: rag_search("2 + 4 + 6")                         │
│ ├─ Searches document vectorstore                        │
│ ├─ Returns: "Error during RAG search:" (no math docs)   │
│ ├─ previous_results[1] = "Error..."                     │
│ └─ ⚠️ PROBLEM: Step 1 fails to return numeric value     │
│                                                          │
│ STEP 2: calculator(input="<result_1>")                   │
│ ├─ Substitute <result_1> → "Error during RAG search:"   │
│ ├─ Try to evaluate: eval("Error during RAG search:")    │
│ ├─ ❌ SyntaxError: invalid syntax                        │
│ └─ Final result: Syntax error                           │
│                                                          │
│ OUTPUT: "Calculator syntax error for expression         │
│         'Error during RAG search:': invalid syntax"     │
│                                                          │
│ Root Cause: RAG tool was used for math problem!         │
└──────────────────────────────────────────────────────────┘
```

### Aggregator & Validator

```
┌──────────────────────────────────────────────────────────┐
│ AGGREGATOR_NODE (nodes.py:893)                           │
│                                                          │
│ Synthesizes results from all steps:                      │
│ - Combines: "Error" + "SyntaxError"                      │
│ - Generates: Final answer text                          │
│ - Prepares: UI blocks                                   │
│                                                          │
│ OUTPUT: Error message instead of "12"                    │
└──────────────────────────────────────────────────────────┘
```

---

## Node Descriptions

### 1. **DETECTOR_NODE** (Pattern-based, NO LLM)
- **Purpose:** Quick query analysis
- **Inputs:** `query`
- **Outputs:** 
  - `lightweight_detected`: "greeting" | "weather" | "faq" | "other"
  - `query_complexity`: "trivial" | "simple" | "complex" | "very_complex"
  - `detected_intent`: "greeting" | "calculation" | "comparison" | "visual" | etc.
  - `execution_mode`: "simple" | "multi_step"
- **Cost:** ⭐ Zero LLM calls
- **Location:** `orchestrator/nodes.py:470`
- **File:** `orchestrator/detector.py` (patterns)

### 2. **SIMPLE_QUERY_NODE** (Direct handling, NO LLM)
- **Purpose:** Handle simple queries directly
- **Handles:**
  - `greeting` → generate_greeting tool
  - `weather` → routes to weather_handler
  - `faq` → creates 1-step RAG plan
- **Cost:** ⭐ Zero LLM calls (uses tools, not LLM)
- **Location:** `orchestrator/nodes.py:520`

### 3. **PLANNER_NODE** (LLM-based planning)
- **Purpose:** Create multi-step execution plan
- **Process:**
  1. Calculate adaptive step count (1-5 steps)
  2. Build planner prompt with available tools
  3. Call LLM to generate JSON plan
  4. Validate plan structure
  5. Handle retry with different strategy
- **Cost:** 💰 LLM call #1
- **Location:** `orchestrator/nodes.py:612`
- **Available Tools:** `rag_search`, `calculator`, `summarize`, `extract_info`

### 4. **EXECUTOR_NODE** (Deterministic tool invocation)
- **Purpose:** Execute each step of the plan
- **Process:**
  1. For each step:
     - Normalize placeholders (`[result of step 1]` → `<result_1>`)
     - Substitute previous results
     - Call appropriate tool
     - Store result for next step
  2. Handle tool-specific logic:
     - `rag_search`: Preserve sources
     - `calculator`: Validate expressions
     - `extract_info`: Parse text
     - Others: Standard invocation
- **Cost:** ⭐ Zero LLM calls (tool calls only)
- **Location:** `orchestrator/nodes.py:772`

### 5. **AGGREGATOR_NODE** (Synthesis)
- **Purpose:** Combine multi-step results
- **Process:**
  1. Collect results from all executor steps
  2. Synthesize final answer (may use LLM)
  3. Prepare UI blocks
  4. Extract sources for attribution
- **Cost:** 💰 May call LLM for synthesis
- **Location:** `orchestrator/nodes.py:893`

### 6. **VALIDATOR_NODE** (Quality assurance)
- **Purpose:** Validate answer quality & confidence
- **Process:**
  1. Calculate confidence score (0.0-1.0)
  2. Check answer length & relevance
  3. If low confidence: Trigger retry logic
  4. Max 3-5 retry attempts
- **Cost:** ⭐ No LLM (confidence scoring)
- **Location:** `orchestrator/nodes.py:455`

### Legacy Nodes (Deprecated, kept for compatibility)
- **INTENT_NODE:** Old intent detection (replaced by detector)
- **RAG_NODE:** Direct document search
- **LLM_FALLBACK_NODE:** Disabled (no web search)
- **WEAR_NODE:** WearDoor feature (stub)

---

## Issues & Observations

### 🔴 **CRITICAL ISSUE #1: Intent Not Used for Routing**

**Problem:**
```python
# Detector detects "calculation" intent:
intent = detect_query_intent(query)  # Returns "calculation"
state["detected_intent"] = intent    # Stored

# BUT routing decision ignores it:
graph.add_conditional_edges(
    "detector",
    lambda state: "simple_query" if state.get("execution_mode") == "simple"
                  else "planner",
    # ❌ No mention of detected_intent
)
```

**Impact:**
- Queries like "What is 2 + 4?" detected as "calculation" but treated as generic complex query
- Unnecessarily routed to planner → unnecessary RAG → failure

**Data:**
| Intent Detected | Routing Decision | Should Route To |
|-----------------|------------------|-----------------|
| calculation | planner | LLM directly (or executor) |
| comparison | planner | ✅ Correct |
| visual | planner | ✅ Correct |
| greeting | simple_query | ✅ Correct |
| weather | simple_query | ✅ Correct |

---

### 🟡 **ISSUE #2: Wrong Tool Selection for Math**

**Problem:**
```
Math Query: "What is 2 + 4?"
    ↓
Planner thinks: "Let me search documents + use calculator"
    ↓
Step 1: rag_search("2 + 4")  ← Unnecessary!
Step 2: calculator("<result_1>")
    ↓
Step 1 returns: "Error: no math docs"
Step 2 gets: "Error..." → Can't calculate
    ↓
Failure
```

**Why it happens:**
- Planner has tools: `[rag_search, calculator, ...]`
- Doesn't know "calculator" can work alone
- Defaults to multi-step: search docs + calculate

**Solution:**
- For "calculation" intent: Use only `calculator` tool
- For "comparison": Use `rag_search` + synthesize
- Intent-based tool selection

---

### 🟡 **ISSUE #3: Unnecessary LLM Calls**

**Problem:**
Planner calls LLM for simple math:
```
LLM CALL: "Break down: What is 2 + 4?"
Response: "Step 1: search, Step 2: calculate"
Cost: ~1-2¢ for simple math that could be instant
```

**Better approach:**
```
Detection: "calculation" intent
Route directly to: calculator (no LLM)
Result: Instant, free
```

**Estimated Impact:**
- 30% of queries are simple math/facts
- Current: 30% × (2-3¢ per LLM call) = 0.6-0.9¢ per 100 queries
- Better: 30% × free = $0 saved

---

### 🟡 **ISSUE #4: Plan Structure Inconsistency**

**Current:**
```python
plan = [
    {"tool": "rag_search", "input": "...", "reason": "..."},
    {"tool": "calculator", "input": "<result_1>", "reason": "..."}
]
```

**Problem:**
- LLM sometimes generates old format: `[result of step 1]`
- Executor has fallback normalization (good!)
- But planner prompt doesn't clearly specify format

**Solution:**
✅ Already fixed - Added explicit instructions to planner prompt

---

### 🟡 **ISSUE #5: No Direct LLM Path**

**Current routing:**
```
Simple Query → simple_query → specific handlers
Complex Query → planner → executor → aggregator
```

**Missing:**
```
LLM-only Query (non-document dependent) → Direct LLM call
```

**Examples:**
- "What is 2 + 4?" → Should call `calculator` directly
- "Explain quantum computing" → Should call LLM directly
- "What's the weather?" → Should call `weather_handler` directly

**Current behavior:**
- These go through planner → over-engineered
- Planner creates unnecessary multi-step plans

---

## Problem Scenarios

### Scenario 1: Mathematical Calculation ❌

```
User: "What is the sum of 2, 4, and 6?"

Timeline:
1. Detector: ✅ "calculation" intent detected
2. Routing: ❌ "other" type → "multi_step" → planner
3. Planner: ❌ Plans: [rag_search, calculator]
4. Executor Step 1: ❌ RAG returns "Error: no docs"
5. Executor Step 2: ❌ calculator tries to evaluate error message
6. Result: ❌ SyntaxError

Expected: 12 (instant)
Actual: Syntax Error (delayed, wrong)
```

---

### Scenario 2: Simple Factual Question ❌

```
User: "What is photosynthesis?"

Timeline:
1. Detector: ✅ "explanation" intent detected (default)
2. Routing: ❌ "other" type → "multi_step" → planner
3. Planner: ❌ Plans: [rag_search, summarize]
4. Executor Step 1: ✅ RAG finds document
5. Executor Step 2: ✅ Summarize returns answer
6. Result: ✅ Works but slow (2 steps)

Expected: Direct answer from LLM (1 step, faster)
Actual: 2 steps, works but inefficient
```

---

### Scenario 3: Comparison ✅

```
User: "Compare Python and JavaScript"

Timeline:
1. Detector: ✅ "comparison" intent detected
2. Routing: ❌ "other" type → "multi_step" → planner
3. Planner: ✅ Plans: [rag_search("Python"), rag_search("JavaScript"), summarize]
4. Executor: ✅ All steps succeed
5. Result: ✅ Good comparison

This works but could be optimized.
```

---

### Scenario 4: Greeting ✅

```
User: "Hello!"

Timeline:
1. Detector: ✅ "greeting" pattern matched
2. Routing: ✅ "simple" → simple_query
3. Simple Query: ✅ Uses greeting handler
4. Result: ✅ Instant response

✅ OPTIMAL
```

---

### Scenario 5: Weather ✅

```
User: "What should I wear today?"

Timeline:
1. Detector: ✅ "weather" pattern matched
2. Routing: ✅ "simple" → simple_query
3. Simple Query: ✅ Routes to weather_handler
4. Result: ✅ Weather outfit suggestion

✅ OPTIMAL
```

---

## Recommendations

### 🔧 **Immediate Fixes (Priority 1)**

#### 1.1 Use Detected Intent for Routing
**File:** `orchestrator/orchestrator.py`

```python
# Current (line ~91):
graph.add_conditional_edges(
    "detector",
    lambda state: "simple_query" if state.get("execution_mode") == "simple" 
                  else "planner",
)

# Recommended:
def route_by_intent(state):
    intent = state.get("detected_intent", "explanation")
    execution_mode = state.get("execution_mode")
    
    # Direct handlers for specific intents
    if intent == "greeting":
        return "enhanced_greeting"
    elif intent == "weather":
        return "weather_handler"
    elif intent == "calculation":
        return "executor"  # Use calculator tool directly
    elif intent == "simple":
        return "simple_query"
    else:
        # Complex queries go to planner
        return "planner" if execution_mode == "multi_step" else "simple_query"

graph.add_conditional_edges(
    "detector",
    route_by_intent,
    {
        "enhanced_greeting": "enhanced_greeting",
        "weather_handler": "weather_handler",
        "executor": "executor",
        "simple_query": "simple_query",
        "planner": "planner",
    }
)
```

#### 1.2 Add Calculation Handler
**File:** `orchestrator/nodes.py`

```python
def calculation_handler_node(state: OrchestratorState) -> OrchestratorState:
    """
    Direct math calculation handler.
    Bypasses planning for pure calculation queries.
    """
    state["trace"].append("🧮 Math query detected: Direct calculation")
    
    # Create 1-step plan
    state["plan"] = [{
        "tool": "calculator",
        "input": state["query"],
        "reason": "Direct mathematical calculation"
    }]
    
    # Executor will handle it
    return state
```

### 📋 **Short-term Improvements (Priority 2)**

#### 2.1 Intent-Aware Planner Prompt
**File:** `orchestrator/nodes.py` (planner_node around line 660)

```python
# Add to planner prompt:
intent = state.get("detected_intent", "explanation")
intent_guidance = {
    "calculation": "Use ONLY calculator tool - no RAG search needed",
    "comparison": "Search for each item, then compare",
    "visual": "Create detailed structure/visualization output",
}.get(intent, "")

if intent_guidance:
    planner_prompt += f"\n\nINTENT HINT: {intent_guidance}"
```

#### 2.2 Direct LLM Node
**File:** `orchestrator/nodes.py`

```python
def direct_llm_node(state: OrchestratorState) -> OrchestratorState:
    """
    Direct LLM call for non-document-dependent queries.
    Skips planning overhead.
    """
    from generation.llm import get_llm
    
    state["trace"].append("🤖 Direct LLM call (no planning)")
    
    llm = get_llm()
    response = llm.invoke(state["query"])
    answer = response.content if hasattr(response, "content") else str(response)
    
    state["answer"] = answer
    state["sources"] = [{"source": "LLM Knowledge", "page": None}]
    state["candidate_source"] = "llm"
    
    return state
```

### 🎯 **Long-term Redesign (Priority 3)**

#### 3.1 New Routing Strategy
```
Intent: greeting       → enhanced_greeting_node
Intent: weather        → weather_handler_node
Intent: calculation    → executor_node (calculator only)
Intent: comparison     → planner_node
Intent: visual         → planner_node
Intent: process        → planner_node
Intent: explanation    → direct_llm_node (or planner)
```

#### 3.2 Tool Selection by Intent
```python
INTENT_TO_TOOLS = {
    "calculation": ["calculator"],
    "comparison": ["rag_search", "summarize"],
    "visual": ["rag_search", "extract_info"],
    "process": ["rag_search", "summarize"],
    "data": ["rag_search", "extract_info"],
}
```

#### 3.3 Adaptive Planning
- Planner uses intent to select tools
- Planner uses complexity to determine steps
- Planner avoids unnecessary tools based on query type

---

## Summary Table

| Issue | Current | Recommended | Priority | Impact |
|-------|---------|-------------|----------|--------|
| Intent not used for routing | Detected but ignored | Use for routing | P1 | High - Math fails |
| Wrong tools for math | RAG + calculator | Calculator only | P1 | High - Fails |
| Unnecessary LLM calls | All queries → planner | Intent-aware | P2 | Medium - Cost |
| No direct LLM path | Missing | Add direct_llm_node | P2 | Medium - Speed |
| Plan inconsistency | Sometimes broken | ✅ Fixed | P1 | Low - Works now |

---

## Files to Modify

1. **`orchestrator/orchestrator.py`** (lines 91-135)
   - Update routing logic to use intent
   - Add new conditional edges

2. **`orchestrator/nodes.py`**
   - Add `calculation_handler_node()` (~line 610)
   - Add `direct_llm_node()` (~line 550)
   - Update `planner_node()` prompt (~line 660)

3. **`orchestrator/detector.py`**
   - Enhance detection patterns (optional)

---

## Testing Strategy

### Test Case 1: Math Calculation
```
Input: "What is 2 + 4 + 6?"
Expected Route: detector → calculation_handler → executor → answer "12"
Expected Steps: 1 (calculator only)
Expected Cost: ⭐ No LLM call
```

### Test Case 2: Greeting
```
Input: "Hello!"
Expected Route: detector → enhanced_greeting → answer
Expected Steps: 1 (instant)
Expected Cost: ⭐ No LLM call
```

### Test Case 3: Comparison
```
Input: "Compare Python and JavaScript"
Expected Route: detector → planner → executor → aggregator → answer
Expected Steps: 3+ (search each, summarize)
Expected Cost: 💰 1 LLM call (planning)
```

### Test Case 4: Factual Question
```
Input: "What is photosynthesis?"
Expected Route: detector → direct_llm → answer
Expected Steps: 1 (LLM only, no RAG)
Expected Cost: 💰 1 LLM call
```

---

**Document Status:** ✅ Complete  
**Next Action:** Prioritize and implement Priority 1 fixes

