# Orchestrator Redesign: Query Decomposition with Scalable Data Sources

**Version:** 2.0 - Enterprise Architecture  
**Date:** March 21, 2026  
**Status:** Implementation Ready  
**Scope:** Option 2 with MCP/Tool extensibility

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Overview](#architecture-overview)
3. [Design Principles](#design-principles)
4. [Core Components](#core-components)
5. [Data Models](#data-models)
6. [Implementation Phases](#implementation-phases)
7. [File Structure](#file-structure)
8. [Configuration & Routing](#configuration--routing)
9. [Example Flows](#example-flows)
10. [Testing Strategy](#testing-strategy)
11. [Future Extensions](#future-extensions)

---

## Executive Summary

**Current Problem:**
- Single query → Single RAG answer → Web fallback
- Can't handle complex multi-part queries efficiently
- No source attribution or conflict detection
- Not extensible to new data sources (MCP, APIs, tools)
- Hardcoded flow, can't adapt routing

**Proposed Solution:**
- Decompose complex queries into n sub-queries (scalable)
- Route each sub-query to applicable data sources
- Execute in parallel where possible
- Aggregate answers with citations and confidence
- Detect conflicts between sources
- Pluggable architecture for MCP/API/tool integration

**Key Benefits:**
- ✅ Handles unlimited sub-questions (not just 3)
- ✅ MCP-ready through abstraction layer
- ✅ Configurable routing (change at runtime)
- ✅ Clear source attribution
- ✅ Confidence tracking per source
- ✅ Conflict detection across sources
- ✅ Production-grade extensibility

---

## Architecture Overview

### High-Level Data Flow

```
User Query
    ↓
┌─────────────────────────────────────┐
│  Intent Detection Node              │
│  (Classify as knowledge/wear/etc)   │
└─────────────────────────────────────┘
    ↓
    ├─→ greet → END
    ├─→ wear → END
    └─→ knowledge ↓
        ┌──────────────────────────────────┐
        │ Query Decomposition Node         │
        │ Extract n sub-questions          │
        │ Classify each sub-query type     │
        └──────────────────────────────────┘
            ↓
        ┌──────────────────────────────────┐
        │ Source Registry Routing          │
        │ For each sub-query:              │
        │ - Consult registry               │
        │ - Get applicable sources         │
        │ - Create Send() for execution    │
        └──────────────────────────────────┘
            ↓
        [PARALLEL EXECUTION WITH Send()]
         /    |     |     |      \
      RAG   Web   API   MCP   [Future Sources]
        \    |     |     |      /
         \   |     |     |     /
        ┌─────────────────────────────┐
        │ Source Execution Nodes       │
        │ (Generic, source-agnostic)   │
        └─────────────────────────────┘
            ↓
        ┌─────────────────────────────┐
        │ Answer Aggregation          │
        │ Combine n×m results         │
        │ Merge citations             │
        │ Calculate confidence        │
        └─────────────────────────────┘
            ↓
        ┌─────────────────────────────┐
        │ Conflict Detection          │
        │ Compare answers by topic    │
        │ Mark contradictions         │
        └─────────────────────────────┘
            ↓
          Response to User
          {answer, citations, confidence,
           conflicts, source_metadata}
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Orchestrator Graph                      │
│  (LangGraph manages state & routing)                    │
└─────────────────────────────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────────┐
        │    Orchestrator Nodes (V2)           │
        ├──────────────────────────────────────┤
        │ • intent_node                        │
        │ • decompose_query_node               │
        │ • route_sub_queries_node             │
        │ • execute_source_node (generic)      │
        │ • aggregate_answers_node             │
        │ • detect_conflicts_node              │
        └──────────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────────┐
        │    Source Registry                   │
        │  (Manages data sources & routing)    │
        └──────────────────────────────────────┘
                           ↓
        ┌────┬──────┬──────┬──────┬─────────┐
        ↓    ↓      ↓      ↓      ↓         ↓
     ┌────┐ ┌───┐ ┌───┐ ┌────┐ ┌───┐  [Future]
     │RAG │ │Web│ │API│ │MCP │ │DB │
     │Src │ │Src│ │Src│ │Src │ │Src│
     └────┘ └───┘ └───┘ └────┘ └───┘
```

---

## Design Principles

### 1. **Abstraction of Data Sources**
- All data sources implement common `DataSource` interface
- Decoupled from orchestrator node logic
- Easy to swap, add, or remove sources

### 2. **Configurable Routing**
- Routing rules defined in registry, not hard-coded
- Change behavior without code changes
- Support dynamic registration at runtime

### 3. **Scalability**
- No hardcoded limits (n sub-queries, m sources)
- Parallel execution with LangGraph Send()
- Efficient resource usage

### 4. **Source Agnosticism**
- Nodes don't care about source type
- Work with RAG, Web, APIs, MCPs, DBs equally
- Easy to add new source types

### 5. **Citation & Attribution**
- Every answer traced to source
- Confidence scores per answer
- Clear metadata for debugging

### 6. **Conflict Detection**
- Compare answers from multiple sources
- Highlight contradictions
- Severity levels (high/medium/low)

### 7. **Future-Proof MCP Integration**
- MCPToolSource already abstracted
- Tool definitions map to sources
- Function calling compatible

---

## Core Components

### Component 1: Data Source Abstraction

**File:** `orchestrator/sources/base.py`

```python
class SourceResult:
    """Standard result from any data source"""
    - answer: str
    - citations: List[dict]
    - confidence: float (0.0-1.0)
    - metadata: dict
    - source_name: str
    - source_type: str ('rag'|'web'|'api'|'mcp'|'db')
    - timestamp: datetime

class DataSource(ABC):
    """Abstract base for all sources"""
    
    Methods:
    - query(query: str, metadata: dict) → SourceResult
    - is_applicable(query: str, query_type: str) → bool
    - get_config() → dict
```

### Component 2: Source Registry

**File:** `orchestrator/sources/registry.py`

```python
class SourceRegistry:
    """Manages and routes to data sources"""
    
    Methods:
    - register_source(source: DataSource) → None
    - register_routing_rule(query_type: str, source_names: List[str]) → None
    - get_applicable_sources(query: str, query_type: str) → List[DataSource]
    - get_source(name: str) → DataSource
    - list_sources() → List[dict]
```

### Component 3: Source Implementations

**File:** `orchestrator/sources/rag_source.py`
- Wraps RAG chain as DataSource
- Manages document citations
- Calculates relevance-based confidence

**File:** `orchestrator/sources/web_source.py`
- Wraps DuckDuckGo (or other search API) as DataSource
- Extracts URLs as citations
- Quality-based confidence scoring

**File:** `orchestrator/sources/mcp_source.py` (Future)
- Wraps MCP tool definitions as DataSource
- Handles tool parameter mapping
- Manages tool execution

**File:** `orchestrator/sources/api_source.py` (Future Template)
- Template for REST APIs
- Generic API source implementation

### Component 4: State Management

**File:** `orchestrator/state.py`

```python
SubQuery:
  - id: str (q1, q2, ..., q_n)
  - text: str
  - type: str (knowledge|current|comparative|analysis)
  - priority: int

SourceAnswer:
  - sub_query_id: str
  - source_name: str
  - source_type: str
  - answer_text: str
  - citations: List[dict]
  - confidence: float
  - timestamp: str

OrchestratorState:
  - Original fields (user_id, query, intent, trace)
  - is_complex_query: bool
  - sub_queries: List[SubQuery]
  - source_answers: List[SourceAnswer]
  - answer: str
  - all_citations: List[dict]
  - confidence_score: float
  - source_conflicts: List[dict]
```

### Component 5: Orchestrator Nodes

**File:** `orchestrator/nodes_v2.py`

Nodes:
1. `decompose_query_node` - Breaks query into n sub-queries
2. `route_sub_queries_node` - Routes each to sources via registry
3. `execute_source_node` - Generic executor for any source
4. `aggregate_answers_node` - Merges n×m answers
5. `detect_conflicts_node` - Finds contradictions
6. Helper: `extract_sub_queries()` - LLM-based decomposition

### Component 6: Updated Schemas

**File:** `api/schemas.py`

New models:
- `Citation` - Individual citation object
- `SourceConflict` - Contradiction info
- Updated `QueryResponse` - Includes citations, confidence, conflicts

---

## Data Models

### SubQuery Type

```python
class SubQuery(TypedDict):
    id: str                    # "q1", "q2", "q3", ... "q_n"
    text: str                  # "What is agentic AI?"
    type: str                  # "knowledge" | "current" | "comparative" | "analysis"
    priority: int              # 1, 2, 3 for ordering
```

**Types Explained:**
- `knowledge`: Conceptual, timeless (RAG good)
- `current`: Recent/latest info (Web good)
- `comparative`: Compare entities (Web + RAG)
- `analysis`: Requires reasoning (LLM good)

### SourceAnswer Type

```python
class SourceAnswer(TypedDict):
    sub_query_id: str          # "q1"
    source_name: str           # "document_rag", "web_search", "glassdoor_mcp"
    source_type: str           # "rag", "web", "api", "mcp", "db"
    answer_text: str           # The actual answer
    citations: List[dict]      # [{"text": "...", "url": "...", "page": 1}]
    confidence: float          # 0.0-1.0
    timestamp: str             # ISO format
```

### Citation Model

```python
class Citation(BaseModel):
    text: str                  # Excerpt from source
    source: str                # "doc_name.pdf", "tcs.com", "glassdoor"
    source_type: str           # "rag", "web", "api"
    url: Optional[str]         # For web/api sources
    confidence: float          # How confident is this citation
```

### SourceConflict Model

```python
class SourceConflict(BaseModel):
    topic: str                 # "TCS Agentic AI usage"
    sources: List[str]         # ["document_rag", "web_search"]
    conflicting_statements: List[str]
    severity: str              # "high" | "medium" | "low"
```

### Updated QueryResponse

```python
class QueryResponse(BaseModel):
    answer: str                # Final merged answer
    sources: List[SourceInfo]  # Legacy field
    
    # NEW FIELDS
    citations: List[Citation]  # All citations with sources
    confidence_score: float    # Overall confidence (0.0-1.0)
    source_conflicts: Optional[List[SourceConflict]]
    sub_answers: Optional[List[dict]]  # Detailed breakdown per sub-query
```

---

## Implementation Phases

### Phase 1: Source Abstraction Foundation ⭐ CRITICAL

**Files to Create:**
- `orchestrator/sources/__init__.py` (empty, make directory a package)
- `orchestrator/sources/base.py` (DataSource, SourceResult)
- `orchestrator/sources/registry.py` (SourceRegistry)

**Why First:**
- Foundation for everything else
- No dependencies on other changes
- Can test in isolation

**Deliverable:** Global registry ready to accept sources

---

### Phase 2: Source Implementations

**Files to Create:**
- `orchestrator/sources/rag_source.py`
- `orchestrator/sources/web_source.py`
- `orchestrator/sources/mcp_source.py` (stub)
- `orchestrator/sources/api_source.py` (template)

**What it does:**
- Wrap existing RAG chain as RAG source
- Wrap web search as Web source
- Create templates for future sources

**Deliverable:** All sources registered and callable

---

### Phase 3: State Evolution

**Files to Modify:**
- `orchestrator/state.py`

**Changes:**
- Add SubQuery, SourceAnswer, ConflictInfo types
- Update OrchestratorState with new fields
- Keep backward compatibility for old fields

**Deliverable:** State structure ready for multi-query handling

---

### Phase 4: API Schemas Update

**Files to Modify:**
- `api/schemas.py`

**Changes:**
- Add Citation, SourceConflict models
- Update QueryResponse with new fields
- Keep existing fields for compatibility

**Deliverable:** API can return rich response metadata

---

### Phase 5: New Orchestrator Nodes

**Files to Create:**
- `orchestrator/nodes_v2.py`

**Nodes to Create:**
1. `decompose_query_node` - Break into sub-queries
2. `route_sub_queries_node` - Route to sources
3. `execute_source_node` - Generic executor
4. `aggregate_answers_node` - Merge results
5. `detect_conflicts_node` - Find contradictions

**Helpers:**
- `extract_sub_queries()` - LLM decomposition

**Deliverable:** All nodes functional and testable

---

### Phase 6: Validator Updates

**Files to Modify:**
- `orchestrator/validator.py`

**Changes:**
- Add `route_after_decomposition()` function
- Handle complex vs simple query routing
- Keep existing validators

**Deliverable:** Router knows when to use new path

---

### Phase 7: Orchestrator Graph Redesign

**Files to Modify:**
- `orchestrator/orchestrator.py`

**Changes:**
- Add new nodes to graph
- Update routing with conditional_edges
- Implement Send() for parallel execution
- Maintain backward compatibility

**Deliverable:** Full graph with new flow and old fallback

---

### Phase 8: Registry Configuration

**Files to Create:**
- `orchestrator/sources/config.py` (optional, for advanced use)

**What it does:**
- Bootstrap registry with sources
- Define routing rules
- Load from config files (future)

**Deliverable:** Easy way to configure sources

---

### Phase 9: Integration Testing

**Files to Create:**
- `backend/tests/test_decomposition.py`
- `backend/tests/test_sources.py`
- `backend/tests/test_orchestrator_v2.py`

**Test Cases:**
- Single query → handled by old path
- 2-part query → handled by new path
- 5-part query → handled by new path
- Conflict detection → detect contradictions
- Citations → all sources cited
- Confidence → scores calculated

**Deliverable:** 80%+ code coverage

---

### Phase 10: End-to-End Testing

**Test Scenarios:**
1. Simple query: "What is agentic AI?" (Q1 only)
2. Dual query: "What is it and how does TCS use it?" (Q1+Q2)
3. Triple query: Full TCS vs PWC comparison (Q1+Q2+Q3)
4. Complex query: 5+ sub-questions (Q1-Q5)

**Success Criteria:**
- ✅ All parts answered
- ✅ Citations present
- ✅ Confidence scores reasonable
- ✅ Conflicts detected when present
- ✅ Response time < 5 seconds

---

## File Structure

```
backend/
├── orchestrator/
│   ├── __init__.py
│   ├── orchestrator.py (MODIFY - add new graph paths)
│   ├── nodes.py (KEEP - old nodes)
│   ├── nodes_v2.py (NEW - v2 nodes)
│   ├── state.py (MODIFY - extend state)
│   ├── validator.py (MODIFY - add routing)
│   ├── intent.py
│   ├── answer_check.py
│   ├── context.py
│   ├── trace.py
│   ├── sources/ (NEW DIRECTORY)
│   │   ├── __init__.py (NEW)
│   │   ├── base.py (NEW - abstraction)
│   │   ├── registry.py (NEW - registry)
│   │   ├── config.py (NEW - optional)
│   │   ├── rag_source.py (NEW)
│   │   ├── web_source.py (NEW)
│   │   ├── mcp_source.py (NEW - template)
│   │   ├── api_source.py (NEW - template)
│   │   └── __pycache__/
│   ├── ui/
│   ├── streaming/
│   └── __pycache__/
├── api/
│   ├── app.py
│   ├── schemas.py (MODIFY - new models)
│   ├── dependencies.py
│   └── __pycache__/
├── tests/ (NEW - optional)
│   ├── test_decomposition.py
│   ├── test_sources.py
│   ├── test_orchestrator_v2.py
│   └── test_end_to_end.py
└── ORCHESTRATOR_REDESIGN.md (THIS FILE)
```

---

## Configuration & Routing

### Runtime Registration (In `main.py` or `app.py`)

```python
from orchestrator.sources.registry import source_registry
from orchestrator.sources.rag_source import RAGSource
from orchestrator.sources.web_source import WebSearchSource

# Initialize registry
def init_sources():
    rag_chain = get_rag_chain()
    
    # Register sources
    source_registry.register_source(RAGSource(rag_chain))
    source_registry.register_source(WebSearchSource())
    
    # Define routing rules
    source_registry.register_routing_rule(
        "knowledge",
        ["document_rag"]  # Only RAG for knowledge
    )
    
    source_registry.register_routing_rule(
        "current",
        ["web_search"]  # Only web for current
    )
    
    source_registry.register_routing_rule(
        "comparative",
        ["document_rag", "web_search"]  # Both needed
    )
    
    source_registry.register_routing_rule(
        "analysis",
        ["document_rag", "web_search"]  # Both for reasoning
    )

# Call during startup
init_sources()
```

### Future: Config File-Based (Optional)

```yaml
# sources.yaml
sources:
  - name: document_rag
    type: rag
    enabled: true
    config:
      priority: 1

  - name: web_search
    type: web
    enabled: true
    config:
      engine: duckduckgo
      priority: 2
      
  - name: glassdoor
    type: mcp
    enabled: false
    config:
      tool: glassdoor_query
      priority: 3

routing_rules:
  knowledge:
    - document_rag
  current:
    - web_search
  comparative:
    - document_rag
    - web_search
  analysis:
    - document_rag
    - web_search
```

---

## Example Flows

### Example 1: Simple Query (1 sub-question)

**User Input:**
```
"What is agentic AI?"
```

**Flow:**
```
1. Intent detection → "knowledge"
2. Decompose query → [Q1: "What is agentic AI?" (type: knowledge)]
3. Router → Registry says: ["document_rag"]
4. Execute:
   - Q1 → RAG source
     Result: {answer: "Agentic AI is...", confidence: 0.95}
5. Aggregate → Single answer
6. Conflicts → None (only one source)
7. Response → {answer, citations, confidence: 0.95}

Execution time: ~0.8s
```

### Example 2: Dual Query (2 sub-questions)

**User Input:**
```
"What is agentic AI and how is TCS using it?"
```

**Flow:**
```
1. Intent detection → "knowledge"
2. Decompose query →
   [Q1: "What is agentic AI?" (type: knowledge),
    Q2: "How is TCS using agentic AI?" (type: current)]
3. Router:
   - Q1 → Registry says: ["document_rag"]
   - Q2 → Registry says: ["web_search"]
4. Execute (PARALLEL with Send()):
   - Q1 → RAG: {answer: "...", confidence: 0.95}
   - Q2 → Web: {answer: "...", confidence: 0.80}
5. Aggregate →
   "Agentic AI is... TCS is using it for..."
6. Conflicts → None
7. Response →
   {answer, citations: [doc_ref, url_ref], confidence: 0.875}

Execution time: ~1.5s (parallel saves time vs sequential ~2.3s)
```

### Example 3: Triple Query (3 sub-questions) - TCS vs PWC

**User Input:**
```
"What is agentic AI and how TCS is using it, also compare TCS vs PWC
which is best place to work with Agentic AI projects?"
```

**Flow:**
```
1. Intent detection → "knowledge"
2. Decompose query →
   [Q1: "What is agentic AI?" (type: knowledge),
    Q2: "How is TCS using agentic AI?" (type: current),
    Q3: "Compare TCS vs PWC for agentic AI work" (type: comparative)]
3. Router:
   - Q1 → Registry says: ["document_rag"]
   - Q2 → Registry says: ["web_search"]
   - Q3 → Registry says: ["web_search", "document_rag"]
4. Execute (PARALLEL):
   - Q1 → RAG: {answer: "Agentic AI is...", confidence: 0.95}
   - Q2 → Web: {answer: "TCS using in X, Y, Z", confidence: 0.82}
   - Q3 → Web: {answer: "PWC in A, B", confidence: 0.80}
   - Q3 → RAG: {answer: "Static comparison", confidence: 0.85}
5. Aggregate →
   "Agentic AI is... TCS is using... PWC is using...
    Comparison: TCS strengths: X,Y; PWC strengths: A,B"
6. Conflicts →
   Check: Does TCS web answer conflict with TCS RAG answer?
   Result: Minor wording differences, severity: LOW
7. Response →
   {answer, citations: [4 sources], confidence: 0.855,
    conflicts: [{severity: low, sources: [web, rag]}]}

Execution time: ~1.8s (3 queries, 4 executions, parallelized)
```

### Example 4: Adding MCP Tool (Future)

**After MCP integration:**

```python
from orchestrator.sources.mcp_source import MCPToolSource

# Add tool dynamically
glassdoor_tool = MCPToolSource({
    "name": "glassdoor_reviews",
    "tool_type": "mcp",
    "applicable_types": ["comparative", "analysis"],
    "description": "Get company reviews from Glassdoor"
})
source_registry.register_source(glassdoor_tool)

# Update routing
source_registry.register_routing_rule(
    "comparative",
    ["document_rag", "web_search", "glassdoor_reviews"]
)
```

**Same query now gets:**
- Q1: RAG answer
- Q2: Web answer  
- Q3: Web + RAG + Glassdoor (3 sources!)
  - Glassdoor: "TCS: 3.8/5, PWC: 4.1/5"
- Better conflict detection with 3 sources

---

## Testing Strategy

### Unit Tests

**test_sources.py:**
```python
def test_rag_source_query():
    source = RAGSource(mock_rag_chain)
    result = source.query("What is agentic AI?")
    assert result.confidence > 0.8
    assert len(result.citations) > 0

def test_web_source_query():
    source = WebSearchSource()
    result = source.query("TCS agentic AI")
    assert 0.5 < result.confidence < 0.95
    assert result.source_type == "web"

def test_registry_registration():
    registry = SourceRegistry()
    registry.register_source(RAGSource(...))
    assert "document_rag" in [s.name for s in registry._sources.values()]
```

### Integration Tests

**test_decomposition.py:**
```python
def test_decompose_single_query():
    query = "What is agentic AI?"
    sub_queries = extract_sub_queries(query)
    assert len(sub_queries) == 1

def test_decompose_triple_query():
    query = "What is agentic AI and how TCS is using it, compare vs PWC?"
    sub_queries = extract_sub_queries(query)
    assert len(sub_queries) == 3
    assert sub_queries[0]["type"] == "knowledge"
    assert sub_queries[1]["type"] == "current"
    assert sub_queries[2]["type"] == "comparative"
```

### End-to-End Tests

**test_orchestrator_v2.py:**
```python
async def test_complex_query_e2e():
    query = "What is agentic AI and how TCS is using it?"
    result = await handle_query("user1", query)
    
    # Assertions
    assert result["answer"] != ""
    assert len(result["citations"]) >= 2
    assert 0 <= result["confidence_score"] <= 1
    assert isinstance(result["source_conflicts"], list)
    assert "tcs" in result["answer"].lower()
```

---

## Future Extensions

### Extension 1: More Data Sources

**Templates Provided:**
- `api_source.py` - For REST APIs
- `mcp_source.py` - For MCP tools
- `db_source.py` - For databases (future)

**Adding Glassdoor Reviews:**
```python
class GlassdoorSource(MCPToolSource):
    def is_applicable(self, query: str, query_type: str) -> bool:
        return "company" in query and query_type in ["comparative", "analysis"]
```

### Extension 2: Advanced Routing

**Conditional Routing:**
```python
# Route based on confidence of previous answer
def smart_routing(sub_query, previous_answer_confidence):
    if previous_answer_confidence > 0.9:
        return ["web_search"]  # Skip expensive RAG
    else:
        return ["document_rag", "web_search"]
```

### Extension 3: Confidence Propagation

**Algorithm:**
```
confidence_final = (
    sum(answer.confidence * answer.importance)
    / sum(answer.importance)
)

importance = {
    "Q1": 0.4,  # Foundational question
    "Q2": 0.3,  # Company usage
    "Q3": 0.3   # Comparison
}
```

### Extension 4: Conflict Resolution

**Current:** Mark conflicts  
**Future:** Use LLM to reconcile differences

```python
async def resolve_conflict(statements: List[str]) -> str:
    prompt = f"""
    These sources say different things:
    {statements}
    
    Synthesize a unified answer that acknowledges both perspectives.
    """
    # LLM generates reconciliation
```

### Extension 5: Tool-Based Routing

**Function Calling Integration:**
```python
# Each source becomes a tool
tools = [
    {
        "name": "query_documents",
        "source": "document_rag",
        "description": "Search uploaded documents"
    },
    {
        "name": "search_web",
        "source": "web_search",
        "description": "Search the internet"
    }
]

# LLM chooses tools based on query
messages = [
    {"role": "user", "content": query},
]
response = client.messages.create(..., tools=tools)
```

---

## Success Criteria

### Functional Requirements
- ✅ Handle single queries (backward compatible)
- ✅ Handle 2-5 sub-questions correctly
- ✅ Handle 10+ sub-questions (stress test)
- ✅ Route to appropriate sources per query_type
- ✅ Execute in parallel where possible
- ✅ Merge answers coherently
- ✅ Detect conflicts between sources
- ✅ Provide citations for all answers

### Non-Functional Requirements
- ✅ Single query: < 1.5s latency
- ✅ Dual query: < 2s latency
- ✅ Triple query: < 2.5s latency
- ✅ Code coverage: > 80%
- ✅ All existing tests pass
- ✅ New tests added for new features

### Extensibility Requirements
- ✅ Add new source without touching orchestrator
- ✅ Change routing rules without redeploying
- ✅ Support MCP tools transparently
- ✅ Support REST APIs transparently
- ✅ Support future database sources

---

## Migration Strategy

### Backward Compatibility

**Existing Code:**
- Old `nodes.py` stays, still used for simple queries
- Old flow unchanged for non-complex queries
- Old `QueryResponse` works with new fields being optional

**New Code:**
- New `nodes_v2.py` handles complex queries
- Intent router decides: old path vs new path
- Both paths converge at response assembly

**Migration Path:**
```
User Query
    ↓
intent_node
    ↓
route_after_decomposition (NEW)
    ├─→ Simple Query (not complex)
    │   └─→ OLD FLOW (rag → validate)
    │
    └─→ Complex Query (is complex)
        └─→ NEW FLOW (decompose → route → execute → aggregate)
```

### Gradual Rollout

**Phase 1:** Deploy with new infra, old flow only (0% new path)  
**Phase 2:** Enable new path for <5% queries  
**Phase 3:** Enable for <25% queries  
**Phase 4:** Enable for all queries, keep rollback option  
**Phase 5:** Remove old path (if stable)

---

## Rollback Plan

If issues arise:

```python
# Quick disable in validator.py
def route_after_decomposition(state: OrchestratorState):
    # ROLLBACK: Force old path
    return "knowledge"  # Skips decompose logic
```

---

## Documentation

### For Developers

- This document (ORCHESTRATOR_REDESIGN.md)
- Code comments explaining source interface
- Example: Adding a new source type
- Test cases as documentation

### For Operators

- How to add new data source
- How to configure routing rules
- How to monitor/debug failures
- Performance tuning guide (future)

---

## Questions & Answers

**Q: What if decomposition fails?**  
A: Fallback to original query, route to knowledge flow

**Q: What if a source times out?**  
A: Continue with other sources, mark in metadata

**Q: How are conflicts displayed to users?**  
A: In response metadata, UI can highlight

**Q: Can I add a source at runtime?**  
A: Yes, via `source_registry.register_source()`

**Q: Total code changes?**  
A: ~2000 lines new, ~300 lines modified

**Q: Timeline?**  
A: 2-3 weeks for full implementation + testing

---

## Document Version History

| Version | Date | Status | Changes |
|---------|------|--------|---------|
| 2.0 | Mar 21, 2026 | Ready for Implementation | Scalable architecture with MCP support |
| 1.0 | Mar 20, 2026 | Initial Draft | Original Option 2 plan |

---

**Document prepared for implementation reference.**  
**Ready to proceed with Phase 1: Source Abstraction Foundation**
