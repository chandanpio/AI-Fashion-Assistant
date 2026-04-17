# Current Implementation Documentation

**Date**: April 15, 2026  
**Status**: Production-Ready ✅  
**Last Updated**: April 15, 2026

---

## 📋 Overview

A full-stack intelligent document Q&A system with:
- **Backend**: LangChain-based RAG orchestrator with advanced intent detection
- **Frontend**: Modern React UI with 20+ specialized block renderers
- **Architecture**: Intent-driven rendering (backend computes, frontend renders)
- **Performance**: 35x faster (2.9 min → <5 sec) via frontend rendering

---

## 🏗️ Backend Architecture

### Framework & Setup
- **Framework**: FastAPI
- **Language**: Python 3.9+
- **Entry Points**: 
  - `backend/run.py` - FastAPI server
  - `backend/main.py` - Orchestrator-based query processing

### Core Components

#### 1. **API Layer** (`backend/api/`)
- `app.py` - FastAPI application with `/query` endpoint
- `dependencies.py` - Dependency injection (vector store, LLM, etc.)
- `schemas.py` - Pydantic models for requests/responses
  - `QueryRequest`: `{ question: str, top_k: int }`
  - `QueryResponse`: `{ answer: str, sources: [...], detected_intent: str }`

#### 2. **Vectorstore** (`backend/vectorstore/`)
- `chroma_store.py` - ChromaDB implementation
- `faiss_store.py` - FAISS implementation
- `retriever.py` - Unified retriever interface

#### 3. **Embeddings** (`backend/embeddings/`)
- `hf_embeddings.py` - HuggingFace embeddings
- `cache.py` - Embedding cache for performance

#### 4. **LLM & Generation** (`backend/generation/`)
- `llm.py` - LLM client (Azure OpenAI, OpenAI, local)
- `prompt.py` - System prompts & prompt templates
- `chain.py` - Chain definitions (deprecated, moved to orchestrator)

#### 5. **Data Ingestion** (`backend/ingestion/`)
- `loaders.py` - Document loaders (PDF, DOCX, TXT, MD, HTML)
- `chunkers.py` - Text chunking strategies
- `pipeline.py` - Full ingestion pipeline

#### 6. **Orchestrator** (`backend/orchestrator/`) ⭐ **Core Engine**
- `orchestrator.py` - Main state machine (LangGraph)
- `state.py` - Workflow state definition
- `nodes.py` - Processing nodes (retrieve, detect, generate, validate)
- `answer_check.py` - Answer quality validation
- `detector.py` - Intent detection (pattern-based, no LLM cost)
- `context.py` - Context building
- `validator.py` - Response validation
- `trace.py` - Tracing & debugging
- `tools.py` - Tool definitions
- `helpers.py` - Utility functions

**Orchestrator Workflow:**
```
1. Retrieve → Get relevant docs from vector store
2. Detect Intent → Pattern-match question type
3. Build Context → Prepare context for LLM
4. Generate Answer → LLM generates markdown with blocks
5. Validate → Check answer quality & format
6. Return → Send to frontend with detected_intent
```

#### 7. **Config** (`backend/config/`)
- `settings.py` - Environment configuration (API keys, model names)
- `hardware.py` - Hardware detection (GPU availability)

#### 8. **UI** (`backend/ui/`)
- `streamlit_app.py` - Legacy Streamlit interface (simple RAG UI)

---

## 🎨 Frontend Architecture

### Technology Stack

**Core:**
- React 19 + TypeScript
- Vite (build tool)
- Tailwind CSS 4 + PostCSS (styling)

**Rendering:**
- `react-markdown` - Markdown parsing
- `react-syntax-highlighter` - Code syntax highlighting
- `mermaid` - Diagram rendering
- `recharts` - Data visualization
- `katex` - Math equation rendering

**UI Libraries:**
- Lucide React (icons)
- Radix UI icons
- Custom block components

### Folder Structure

```
frontend/ui/src/
├── App.tsx                      # Main app layout
├── main.tsx                     # Entry point
├── index.css                    # Global styles
├── components/                  # High-level UI modules
│   ├── ResponseRenderer.tsx     # Intent-based smart routing ⭐
│   ├── CardRenderer.tsx         # Markdown → Card layout
│   ├── MessageBubble.tsx        # Chat message display
│   ├── ChatInput.tsx            # Input field
│   ├── Sidebar.tsx              # Right sidebar (documents)
│   ├── LeftSidebar.tsx          # Left sidebar (navigation)
│   ├── DocumentsPanel.tsx       # Document management
│   ├── WearDoorPanel.tsx        # Fashion-specific panel
│   └── RenderersTest.tsx        # Testing component
├── blocks/                      # Specialized block renderers (20+ types)
│   ├── BlockRenderer.tsx        # Block dispatcher ⭐
│   ├── TextBlock.tsx            # Plain text
│   ├── MarkdownBlock.tsx        # Full markdown
│   ├── TableBlock.tsx           # Sortable, filterable tables
│   ├── ChartBlock.tsx           # Charts (Recharts)
│   ├── CodeBlock.tsx            # Code with highlighting
│   ├── MermaidBlock.tsx         # Diagrams
│   ├── ImageBlock.tsx           # Single image
│   ├── ImageGalleryBlock.tsx    # Image grid
│   ├── CardBlock.tsx            # Card component
│   ├── TimelineBlock.tsx        # Timeline layout
│   ├── ComparisonBlock.tsx      # Side-by-side comparison
│   ├── QuoteBlock.tsx           # Quote styling
│   ├── AlertBlock.tsx           # Alert/warning boxes
│   ├── DividerBlock.tsx         # Visual separator
│   ├── ReasoningBlock.tsx       # Step-by-step reasoning
│   ├── ConfidenceBlock.tsx      # Confidence score
│   ├── SourcesBlock.tsx         # Source citations
│   ├── SourcesDetailedBlock.tsx # Detailed sources with metadata
│   ├── PlaylistBlock.tsx        # Playlist/sequence
│   └── index (exports)
├── types/                       # TypeScript definitions
│   ├── blocks.ts                # Block type definitions (union of all)
│   ├── response.ts              # API response types
│   ├── message.ts               # Chat message types
│   └── index.ts
├── hooks/                       # Custom React hooks
│   └── useChatStream.ts         # Chat streaming logic
├── reducers/                    # State management
│   └── chatReducer.ts           # Chat state reduction
└── assets/                      # Static assets
```

### Rendering Pipeline

#### 1. **App Component** (Main Layout)
```tsx
<App>
  <LeftSidebar />      // Navigation
  <Header />           // Title + controls
  <ChatArea>
    <MessageBubble />  // Messages
    <ChatInput />      // User input
  </ChatArea>
  <RightSidebar />     // Documents
</App>
```

#### 2. **Response Rendering** (Intent-Based) ⭐
```
InputQuestion
    ↓
ResponseRenderer(answer, detected_intent)
    ↓
Switch on detected_intent:
├─ "card"       → CardRenderer (parse ### into cards)
├─ "visual"     → Visual content (diagrams, charts)
├─ "comparison" → Comparison layout (side-by-side)
├─ "process"    → Process layout (step-by-step)
└─ default      → MarkdownBlock (standard markdown)
    ↓
BlockRenderer (20+ block types)
    ↓
Rendered UI Components
```

#### 3. **Block Rendering**
```
BlockRenderer processes each block by type:

case "text"        → TextBlock
case "markdown"    → MarkdownBlock (with syntax highlighting)
case "table"       → TableBlock (sortable, filterable)
case "code"        → CodeBlock (language-specific highlighting)
case "mermaid"     → MermaidBlock (diagram rendering)
case "image"       → ImageBlock (with zoom, captions)
case "image_gallery" → ImageGalleryBlock (grid layout)
case "chart"       → ChartBlock (Recharts)
case "timeline"    → TimelineBlock (vertical timeline)
case "comparison"  → ComparisonBlock (2-column)
case "card"        → CardBlock (styled cards)
case "quote"       → QuoteBlock (blockquote styling)
case "alert"       → AlertBlock (warning/info/success)
case "divider"     → DividerBlock (separator)
case "sources"     → SourcesBlock (citations)
case "reasoning"   → ReasoningBlock (steps)
case "confidence"  → ConfidenceBlock (score)
... and more
```

---

## 🔄 Data Flow

### Client → Server

```
User Question
    ↓
ChatInput (frontend) → /query endpoint
    ↓
POST /query { question, top_k }
```

### Server Processing

```
Query Request
    ↓
Orchestrator State Machine:
  1. Retrieve - Search vector store
  2. Detect Intent - Pattern match (card|visual|comparison|process)
  3. Build Context - Format retrieved docs
  4. Generate - LLM creates markdown answer
  5. Validate - Check quality & format
    ↓
QueryResponse {
  answer: "markdown content",
  detected_intent: "card|visual|...",
  sources: [{ source, page }, ...],
  reasoning: "...",
  confidence: 0.85
}
```

### Server → Client

```
QueryResponse
    ↓
MessageBubble receives response
    ↓
ResponseRenderer routes by intent
    ↓
BlockRenderer + Specialized Components
    ↓
Rendered Chat Message
```

---

## 🧠 Key Features

### 1. **Intent Detection** (Backend)
**Purpose**: Determine optimal UI rendering strategy

**Patterns** (No LLM cost):
- `card` - Card grid (headings → cards)
- `visual` - Visual content (diagrams, charts)
- `comparison` - Comparison table (rows with headers)
- `process` - Step-by-step (numbered list)
- `default` - Standard markdown

**Detection**: Regex patterns in question + markdown structure analysis

### 2. **Smart Block Rendering** (Frontend)
**Purpose**: Auto-detect markdown content and render optimally

**Content Analyzers**:
- Table detection → TableBlock (sortable, filterable)
- Code blocks → CodeBlock (syntax highlighting)
- Diagrams → MermaidBlock (mermaid syntax)
- Images → ImageBlock (with zoom, captions)
- Math → KaTeX rendering

### 3. **Vector Store Options**
- **ChromaDB** - Default, in-memory or persistent
- **FAISS** - Scalable, offline search
- **Pluggable** - Easy to add others (Pinecone, Weaviate)

### 4. **Document Ingestion**
- **Loaders**: PDF, DOCX, TXT, MD, HTML
- **Chunkers**: Recursive, semantic, sliding window
- **Pipeline**: Automatic chunking + embedding + vectorstore

### 5. **LLM Support**
- Azure OpenAI (primary)
- OpenAI (API)
- Local models (ollama, huggingface)
- Configurable via `settings.py`

---

## 📦 Block Types Reference

| Block Type | Purpose | Frontend Component | Features |
|---|---|---|---|
| `text` | Plain text | TextBlock | Basic text display |
| `markdown` | Full markdown | MarkdownBlock | Syntax highlighting, math, GFM |
| `table` | Structured data | TableBlock | Sorting, filtering, pagination |
| `code` | Code snippets | CodeBlock | Syntax highlighting per language |
| `mermaid` | Diagrams | MermaidBlock | Flowcharts, sequence, pie charts |
| `image` | Single image | ImageBlock | Zoom, captions, alt text |
| `image_gallery` | Multiple images | ImageGalleryBlock | Grid/carousel layout |
| `chart` | Data visualization | ChartBlock | Bar, line, pie (Recharts) |
| `timeline` | Timeline/process | TimelineBlock | Vertical with status indicators |
| `comparison` | 2-column compare | ComparisonBlock | Side-by-side with headers |
| `card` | Card component | CardBlock | Title, description, meta |
| `quote` | Quote/testimonial | QuoteBlock | Blockquote styling |
| `alert` | Alert/warning | AlertBlock | info, success, warning, error |
| `divider` | Visual separator | DividerBlock | Text or plain line |
| `sources` | Source citations | SourcesBlock | Links to original content |
| `reasoning` | Step-by-step | ReasoningBlock | Numbered steps with details |
| `confidence` | Confidence score | ConfidenceBlock | Percentage with visualization |
| `playlist` | Sequence/playlist | PlaylistBlock | Ordered list of items |

---

## 🚀 Performance Optimizations

### Before (Slow)
```
LLM generates markdown
    ↓
Frontend parses markdown with react-markdown
    ↓
Hope markdown is perfect (often fails)
    ↓
2.9 minutes per response
```

### After (Fast)
```
Backend computes structured data + intent
    ↓
Frontend uses intent-based smart rendering
    ↓
Specialized block components for each type
    ↓
<5 seconds per response (35x faster)
```

**Key Optimizations**:
- ✅ Move rendering from backend to frontend
- ✅ Backend focus: Search + generation only
- ✅ Intent detection without LLM (pattern-based)
- ✅ Specialized renderers for each block type
- ✅ Robust fallback to markdown if parsing fails

---

## 📁 Configuration

### Backend Config (`backend/config/settings.py`)
```python
LLM_MODEL = "gpt-4"           # or "gpt-3.5-turbo"
LLM_TEMPERATURE = 0.3
VECTOR_STORE = "chroma"       # or "faiss"
CHUNK_SIZE = 1024
CHUNK_OVERLAP = 100
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
```

### Frontend Config (`frontend/ui/`)
```json
{
  "API_URL": "http://localhost:8000/query",
  "TIMEOUT": 60000,
  "POLL_INTERVAL": 100
}
```

---

## 🔧 Development Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
python run.py
# API runs at http://localhost:8000
```

### Frontend
```bash
cd frontend/ui
npm install
npm run dev
# UI runs at http://localhost:5173
```

### CLI Scripts
```bash
# Ingest documents
python backend/scripts/ingest_docs.py --path ./data/raw_docs

# Generate answer
python backend/scripts/generate.py --question "What is..."
```

---

## 🧪 Testing

**Test Files** (`testing/`):
- `test_extraction_simple.py` - Block extraction
- `test_intent_simple.py` - Intent detection
- `test_table_extraction.py` - Table parsing
- `test_mermaid_diagram.py` - Diagram rendering
- `test_ui_gen.py` - Full UI generation
- `test_optimizations.py` - Performance tests

---

## 📚 Legacy Components

### Streamlit UI (`backend/ui/streamlit_app.py`)
Simple Q&A interface for quick testing:
```
Question Input → /query → Answer Display → Sources
```

### Old Chain-Based Generation
- Deprecated in favor of orchestrator
- See `ORCHESTRATOR_REDESIGN.md` for migration details

---

## 🎯 Vision & Next Steps

### Current Phase (Phase 3)
✅ Frontend rendering optimization  
✅ Intent-based smart UI  
✅ 20+ block types  
✅ Production-ready UI  

### Future Enhancements
- [ ] Multi-turn conversation with context
- [ ] Streaming response tokens (partial responses)
- [ ] Custom fashion intents (outfit, trend, styling)
- [ ] Advanced filtering & sorting
- [ ] Analytics & usage tracking
- [ ] Dark mode support
- [ ] Accessibility improvements (WCAG 2.1)

---

## 📖 Related Documentation

- [PHASE_3_SUMMARY.md](./PHASE_3_SUMMARY.md) - Phase 3 overview & checklist
- [GENERATIVE_UI_IMPLEMENTATION.md](./GENERATIVE_UI_IMPLEMENTATION.md) - UI architecture details
- [ORCHESTRATOR_REDESIGN.md](../backend/ORCHESTRATOR_REDESIGN.md) - Orchestrator patterns
- [OPTIMIZATION_FINAL_REPORT.md](./OPTIMIZATION_FINAL_REPORT.md) - Performance analysis
- [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md) - Practical examples

---

## ✅ Implementation Status

### Backend ✅
- [x] FastAPI server
- [x] Vector store integration (Chroma, FAISS)
- [x] Document ingestion pipeline
- [x] LLM integration (Azure OpenAI, OpenAI)
- [x] Orchestrator with intent detection
- [x] Answer validation
- [x] Tracing & debugging

### Frontend ✅
- [x] React + TypeScript setup (Vite)
- [x] Chat interface
- [x] 20+ block renderers
- [x] Intent-based smart routing
- [x] Responsive design
- [x] Dark/light mode support
- [x] Markdown + math rendering
- [x] Code syntax highlighting

### Features ✅
- [x] RAG-based Q&A
- [x] Multi-format document support
- [x] Source citations
- [x] Answer validation
- [x] Beautiful response formatting
- [x] High performance (35x faster)

---

**Last Updated**: April 15, 2026  
**Maintained By**: Development Team
