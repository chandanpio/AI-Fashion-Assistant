# Knowledge Graph Summary - Intelligent Document QA

**Generated**: April 12, 2026  
**Status**: Complete Analysis with Visual Diagrams  
**Phase**: Phase 3 (Generative UI Implementation in Progress)

---

## 📊 Quick Reference

### Project at a Glance
- **Name**: Intelligent Document QA (AI Document Assistant)
- **Type**: RAG-based Generative UI Chatbot
- **Architecture**: Python (FastAPI + LangGraph) + React/TypeScript
- **Key Innovation**: 15+ block types for intent-driven visualizations

### Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend API** | FastAPI | Web framework |
| **Orchestration** | LangGraph | Multi-step state machine |
| **LLM Framework** | LangChain | RAG & chain building |
| **Vector Storage** | FAISS/Chroma | Semantic search |
| **Embeddings** | HuggingFace | Text vectorization |
| **Frontend UI** | React 18 + TypeScript | User interface |
| **Bundler** | Vite | Fast development |
| **Styling** | Tailwind CSS | Utility-first CSS |
| **Charts** | Recharts | Interactive data viz |
| **Streaming** | Server-Sent Events | Progressive rendering |

---

## 🗂️ Project Structure (Simplified)

```
intelligent-doc-qa/
├── backend/                      # Python FastAPI application
│   ├── api/                     # FastAPI routes & schemas
│   ├── orchestrator/            # LangGraph state machine (core engine)
│   │   ├── orchestrator.py      # Graph builder
│   │   ├── state.py             # State TypedDict
│   │   ├── nodes.py             # Node implementations
│   │   ├── ui/                  # Phase 3: Block generation
│   │   │   ├── builder.py       # Main block builder
│   │   │   ├── block_generator.py
│   │   │   ├── block_strategies.py
│   │   │   ├── content_analyzer.py
│   │   │   ├── intent_detector.py
│   │   │   └── content_parsers.py
│   │   └── streaming/           # SSE streaming
│   ├── generation/              # LLM & prompts
│   ├── ingestion/               # Document processing
│   ├── vectorstore/             # FAISS/Chroma wrappers
│   ├── embeddings/              # Vector generation
│   └── config/                  # Settings & hardware
│
├── frontend/ui/                 # React/TypeScript application
│   └── src/
│       ├── App.tsx              # Main layout
│       ├── hooks/               # useChatStream hook
│       ├── components/          # Chat, Input, Sidebar
│       ├── blocks/              # 15+ block components
│       │   ├── MarkdownBlock.tsx
│       │   ├── TableBlock.tsx
│       │   ├── ChartBlock.tsx
│       │   ├── CodeBlock.tsx
│       │   └── ... 11 more
│       ├── reducers/            # blockReducer for state
│       └── types/               # TypeScript types
│
└── Documentation/               # Phase 3 planning docs
    ├── PHASE_3_SUMMARY.md
    ├── PHASE_3_ARCHITECTURE_ANALYSIS.md
    ├── GENERATIVE_UI_IMPLEMENTATION.md
    └── ...
```

---

## 🔄 Data Flow (Query → Response → Blocks)

### 1️⃣ User Query (Frontend)
```json
POST /chat
{
  "question": "Show me Q1 revenue trends",
  "user_id": "user123"
}
```

### 2️⃣ Orchestrator Processing (Backend)
```
Detector → Route (simple vs complex)
  └─ Complex → Planner → Executor → Aggregator
     - Planner: Create plan (tools to call)
     - Executor: RAG retrieve + LLM synthesize
     - Aggregator: Final answer + sources
```

### 3️⃣ Block Generation (New Phase 3)
```
1. Intent Detection: Pattern match → "data" intent
2. Block Strategy: Select → [table, chart, sources]
3. Content Analysis: Parse answer for structure
4. Block Creation: Generate UIBlock objects
5. Streaming: Send via SSE
```

### 4️⃣ Frontend Rendering
```
SSE Event → blockReducer → React State → BlockRenderer
   ↓           ↓              ↓             ↓
status_update  ADD_BLOCK   messages[]   TableBlock
block_create   UPDATE_BLOCK  +blocks     ChartBlock
finalize       ✓            +timestamp   SourcesBlock
```

---

## 🧠 Current State (OrchestratorState)

**Core Fields:**
```python
user_id: str                    # User identifier
query: str                      # User question
answer: str | None              # Generated response
sources: List[dict]             # Citation sources
```

**Execution Fields (Phase 1-2):**
```python
plan: List[Dict]                # [{tool, input, reason}, ...]
steps: List[Dict]               # Execution history
execution_mode: str             # "simple" | "multi_step"
lightweight_detected: str       # "greeting" | "faq" | "other"
iteration: int                  # Retry counter
```

**UI/Block Fields (Phase 3):**
```python
blocks: List[Dict]              # Generated block objects
detected_intent: str | None     # "visual", "data", "comparison", etc.
block_strategy: List[str]       # ["table", "chart", "sources"]
block_generation_context: Dict  # Extra data for generation
```

---

## 🎯 Phase 3: Intent-Driven Blocks

### 6 Intent Categories + Block Mappings

| Intent | Pattern Examples | Block Strategy |
|--------|-----------------|-----------------|
| **visual** | "show me", "image", "screenshot" | Image, Gallery, Sources |
| **data** | "metrics", "revenue", "trends" | Table, Chart, Markdown, Sources |
| **comparison** | "compare", "vs", "difference" | Comparison, Table, Sources |
| **process** | "how to", "steps", "install" | Timeline, Code, Markdown, Sources |
| **explanation** | "explain", "what is", "why" | Markdown, Code, Quote, Sources |
| **greeting** | "hello", "hi", "thanks" | Text only (simple) |

### 15 Block Types

| Type | Use Case | Data Structure |
|------|----------|-----------------|
| **markdown** | Rich text | `{type, content: string}` |
| **table** | Structured data | `{type, headers, rows, sortable, filterable}` |
| **chart** | Visualizations | `{type, data, chartType, xAxis, yAxis}` |
| **code** | Code snippets | `{type, code, language, lineNumbers}` |
| **image** | Single image | `{type, url, alt, zoom}` |
| **image_gallery** | Multiple images | `{type, images: [{url, alt}, ...]}` |
| **timeline** | Sequential steps | `{type, steps: [{title, desc, icon}, ...]}` |
| **comparison** | Side-by-side | `{type, items: [{title, content}, ...]}` |
| **card** | Metadata | `{type, title, content, metadata}` |
| **quote** | Highlighted text | `{type, text, author, source}` |
| **playlist** | Links/resources | `{type, items: [{title, url, desc}, ...]}` |
| **alert** | Callout boxes | `{type, severity, title, content}` |
| **divider** | Visual separator | `{type}` |
| **text** | Plain text | `{type, content: string}` |
| **sources** | Citations | `{type, items: [{source, page, snippet}, ...]}` |

---

## 🌐 API Endpoints

### Main Endpoints:

**POST /chat** - Streaming query response
```
Request: { question: str, user_id: str }
Response: Server-Sent Events stream
Events: status, block_create, block_delta, finalize
```

**POST /documents/upload** - Upload documents for RAG
```
Request: multipart form (file: PDF, DOCX, TXT, CSV, XLSX)
Response: { success: bool, filename: str, document_id: str }
```

**POST /query** - Non-streaming query (deprecated)
```
Request: { question: str }
Response: { answer: str, sources: list }
```

**GET /** - Health check
```
Response: { status: "ok" }
```

---

## 🔌 SSE Event Format

### Status Update
```json
data: {"type": "status_update", "status": "planning", "message": "Breaking down query..."}
```

### Block Create
```json
data: {
  "type": "block_create",
  "id": 1,
  "block": {
    "type": "table",
    "content": {"headers": [...], "rows": [...]}
  }
}
```

### Block Delta (Update)
```json
data: {
  "type": "block_delta",
  "id": 1,
  "delta": {"content": {...}}
}
```

### Finalize Response
```json
data: {
  "type": "finalize",
  "answer": "Final answer text",
  "sources": [...]
}
```

---

## 🛠️ Key Components Reference

### Backend Services

| Component | File | Responsibility |
|-----------|------|-----------------|
| **FastAPI App** | `api/app.py` | Route handling |
| **Orchestrator** | `orchestrator/orchestrator.py` | LangGraph state machine |
| **Detector Node** | `orchestrator/nodes.py` | Route simple vs complex |
| **Planner Node** | `orchestrator/nodes.py` | Plan tools |
| **Executor Node** | `orchestrator/nodes.py` | Execute tools |
| **Aggregator Node** | `orchestrator/nodes.py` | Synthesize result |
| **Intent Detector** | `orchestrator/ui/intent_detector.py` | Pattern matching |
| **Content Analyzer** | `orchestrator/ui/content_analyzer.py` | Structure detection |
| **Block Generator** | `orchestrator/ui/block_generator.py` | Block creation |
| **Streaming Runner** | `orchestrator/streaming/streaming_runner.py` | SSE events |
| **RAG Retriever** | `vectorstore/retriever.py` | Vector search |
| **LLM Chain** | `generation/chain.py` | LLM inference |

### Frontend Services

| Component | File | Responsibility |
|-----------|------|-----------------|
| **useChatStream** | `hooks/useChatStream.ts` | SSE subscription |
| **blockReducer** | `reducers/blockReducer.ts` | State mutations |
| **BlockRenderer** | `blocks/BlockRenderer.tsx` | Block dispatcher |
| **App.tsx** | `App.tsx` | Main layout |
| **ChatInput** | `components/ChatInput.tsx` | User input |
| **MessageBubble** | `components/MessageBubble.tsx` | Message display |
| **15+ Blocks** | `blocks/*.tsx` | Visualizations |

---

## ✅ Implementation Status

### ✅ Phase 1-2: COMPLETE
- ✅ Multi-step orchestrator (LangGraph)
- ✅ Tool-based planning & execution
- ✅ RAG stack (retriever, embeddings, vectorstore)
- ✅ SSE streaming infrastructure
- ✅ Frontend state management

### 🔄 Phase 3: IN PROGRESS
- ✅ Intent detection framework (needs refinement)
- ✅ Block generation classes (needs implementation)
- ✅ Content analyzer framework (needs parsing)
- 🟡 Block components (shells exist, need full implementation)
- 🟡 Styling & animations (Tailwind setup ready)

### ⏳ Phase 3: TODO
1. Complete `block_generator.py` with all 15 block methods
2. Implement robust content parsers (tables, code, timelines)
3. Full implementation of advanced block components
4. Error handling & fallback blocks
5. Comprehensive testing
6. Performance optimization

---

## 📐 Design Patterns

| Pattern | Where | Purpose |
|---------|-------|---------|
| **StateGraph** | `orchestrator.py` | FSM for multi-step flows |
| **Reducer Pattern** | `blockReducer.ts` | Immutable state updates |
| **SSE Streaming** | `streaming_runner.py` | Progressive rendering |
| **Intent Strategy** | `block_strategies.py` | Intent → block mapping |
| **Content Analysis** | `content_analyzer.py` | Auto-detect structure |
| **Factory Pattern** | `block_generator.py` | Block creation |
| **React Hooks** | `useChatStream.ts` | State logic encapsulation |
| **Component Composition** | `blocks/*.tsx` | Reusable UI components |

---

## 💡 Key Insights

### 1. **Separation of Concerns**
- Backend handles: Orchestration, RAG, LLM, block generation
- Frontend handles: Display, interaction, progressive rendering
- Clear boundary: SSE events

### 2. **Intent-Driven Design**
- Query intent determines which blocks to show
- No need for per-query customization
- Pattern matching is fast (no LLM overhead)

### 3. **Progressive Rendering**
- Blocks stream individually (not monolithic response)
- User sees progress immediately
- Better perceived performance

### 4. **Reusable Block System**
- Each block type solves one visualization problem
- 15 types cover ~95% of use cases
- Easy to add new types without breaking existing

### 5. **Multi-Layer State Management**
- Backend: OrchestratorState (query execution)
- Frontend: React state (UI display)
- Bridge: SSE events (state delta)

---

## 🚀 Next Steps for Implementation

### Priority 1: Block Generator
- [ ] Implement `table_block()` method
- [ ] Implement `chart_block()` method
- [ ] Implement `code_block()` method
- [ ] Implement remaining block methods

### Priority 2: Content Parsers
- [ ] Robust Markdown table parsing
- [ ] Code block extraction with language detection
- [ ] Timeline step parsing
- [ ] Image extraction & URLs

### Priority 3: Block Components
- [ ] TableBlock with sorting/filtering (Recharts)
- [ ] ChartBlock with multiple chart types
- [ ] CodeBlock with syntax highlighting
- [ ] TimelineBlock with visual steps
- [ ] Remaining 10 components

### Priority 4: Integration & Testing
- [ ] Wire block generation to orchestrator
- [ ] Test SSE event emission
- [ ] Test frontend event handling
- [ ] End-to-end flow testing

### Priority 5: Polish
- [ ] Styling & animations
- [ ] Error handling & fallbacks
- [ ] Performance optimization
- [ ] Documentation & examples

---

## 📚 Supporting Documentation Files

The workspace contains detailed documentation:
- `PHASE_3_SUMMARY.md` - Vision & competitive analysis
- `PHASE_3_ARCHITECTURE_ANALYSIS.md` - Design decisions
- `GENERATIVE_UI_IMPLEMENTATION.md` - Implementation guide
- `PHASE_1_2_IMPLEMENTATION.md` - Orchestrator details

---

## 🔗 Key Integration Points

1. **Orchestrator → Block Generator**
   - `build_ui_blocks(state)` called after aggregation
   - State contains answer, sources, detected_intent

2. **Block Generator → Streaming Runner**
   - Returns list of UIBlock objects
   - Streaming runner emits as SSE events

3. **SSE Events → Frontend**
   - useChatStream hook consumes events
   - blockReducer updates state
   - BlockRenderer displays blocks

4. **User Interaction → Next Query**
   - Chat input captures new query
   - Cycle repeats

---

## 📋 Quick Command Reference

### Backend Commands
```bash
# Start server
python main.py

# Run specific script
python scripts/ingest_docs.py

# Test orchestrator
python test_block_flow.py
```

### Frontend Commands
```bash
# Install deps
npm install

# Dev server
npm run dev

# Build
npm run build
```

---

## ✨ Project Philosophy

> **Transform generic text responses into query-aware, beautifully formatted visualizations.**

This project differentiates itself by:
- Intent detection without LLM overhead (pattern matching)
- 15+ specialized block types vs competitors' 3-4
- Progressive rendering (blocks appear as they're ready)
- Interactive visualizations (sortable tables, zoomable charts)
- Proper attribution (sources for all content)

---

## 📞 Need Updates?

This knowledge graph is stored in session memory:
```
/memories/session/knowledge-graph.md
```

As the codebase evolves, update this file to maintain accurate documentation.

---

**Status**: Knowledge graph prepared and ready for use. Additional diagrams generated showing architecture, data flow, block generation pipeline, directory structure, and implementation status.

