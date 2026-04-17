# Backend Current Implementation - AI Fashion Assistant

**Document Type:** System Architecture Overview  
**Target:** Aligned with Frontend Quick Actions & Intent-Based Rendering  
**Last Updated:** April 2026  

---

## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [API Layer](#api-layer)
3. [Core Components](#core-components)
4. [Orchestration Engine](#orchestration-engine)
5. [Document Processing Pipeline](#document-processing-pipeline)
6. [LLM & Generation](#llm--generation)
7. [Current Limitations & TODOs](#current-limitations--todos)
8. [Integration with Frontend](#integration-with-frontend-quick-actions)

---

## System Overview

### Architecture Stack
- **Framework:** FastAPI (async-capable, CORS-enabled)
- **Orchestration:** LangGraph (state machine for multi-step workflows)
- **LLM:** Cloud-based (Azure OpenAI primary, OpenAI/Anthropic fallback)
- **Embeddings:** BAAI BGE-Large-EN-v1.5 (384-dim vectors, best-in-class quality)
- **Vector Stores:** FAISS (local, fast) or ChromaDB (persistent)
- **Document Processing:** LangChain loaders (PDF, DOCX, TXT, Markdown)

### Current Port
```bash
FastAPI Server: http://localhost:8000
API Base: /api/v1 (can be configured)
Health Check: GET /
```

### CORS Configuration
```python
allow_origins=["http://localhost:5173"]  # Vite dev server
allow_methods=["*"]
allow_headers=["*"]
```

---

## API Layer

### Main Endpoints

#### **1. Health Check**
```
GET /
Response: {"status": "ok"}
```

#### **2. Chat Endpoint** (Primary for Frontend)
```
POST /chat
Request:  QueryRequest { user_id, question, top_k }
Response: StreamingResponse (events)
Purpose:  Main interface for chat messages
```

**QueryRequest Schema:**
```python
class QueryRequest(BaseModel):
    user_id: str | None = None
    question: str           # User's query/message
    top_k: int = 5          # How many documents to retrieve
```

#### **3. Query Endpoint** (Legacy, non-streaming)
```
POST /query
Request:  QueryRequest
Response: QueryResponse
  - answer: str (markdown-formatted)
  - sources: List[SourceInfo]
  - detected_intent: str (optional)
Purpose:  Legacy sync endpoint, useful for testing
```

#### **4. Document Upload**
```
POST /documents/upload
Request:  file (multipart/form-data)
Response: DocumentUploadResponse
  - id: str
  - filename: str
  - size: int
  - message: str

Allowed types: .pdf, .doc, .docx, .txt, .csv, .xlsx
Status: TODO - Document ingestion pipeline not hooked up
```

#### **5. Image Upload** (Planned)
```
POST /images/upload
Status: TODO - For wardrobe photo uploads
```

---

## Core Components

### 1. **Orchestrator Engine** (`orchestrator/orchestrator.py`)

The brain of the backend - routes queries based on detected intent.

**Workflow:**
```
User Query
    ↓
[Detector] → Classify as greeting/faq/query
    ├─→ [Simple Query] (greeting/faq) → Answer directly
    │      ↓
    │   [LLM Response] → Return to frontend
    │
    └─→ [Multi-Step Flow] (research/complex) → Plan tools
           ├─→ [Planner] → Generate step plan
           ├─→ [Executor] → Run tools (RAG, web, etc)
           ├─→ [Aggregator] → Combine results
           └─→ [LLM Response] → Return to frontend
```

**Graph Nodes:**
| Node | Purpose | Status |
|---|---|---|
| `detector` | Intent detection (greeting/faq/research) | ✅ Implemented |
| `simple_query` | Fast path for lightweight queries | ✅ Implemented |
| `planner` | Plans tool usage for complex queries | ✅ Implemented |
| `executor` | Executes planned tools sequentially | ✅ Implemented |
| `aggregator` | Combines multi-step results | ✅ Implemented |
| `llm_fallback` | LLM-only when no docs found | ✅ Implemented |
| `intent` (legacy) | Old intent detection | ⚠️ Deprecated |

**Entry Point:**
```python
def handle_query(user_id: str, query: str):
    # Returns orchestrated response
    # Streams if available
```

### 2. **Detector** (`orchestrator/detector.py`)

Pattern-based query classification (NO LLM CALLS).

**Detected Categories:**
```
- "greeting"   → Simple acknowledgment (hi, hello, how are you, bye, thanks)
- "faq"        → Factoid/definition questions (what is X, who/where/when)
- "research"   → Comparison/analysis queries (compare, pros-cons, how does it work)
- "other"      → Ambiguous, route to full planner
```

**Performance:**
- Zero LLM latency (pure regex)
- ~5ms classification time
- Extensible for new patterns

### 3. **State Management** (`orchestrator/state.py`)

OrchestratorState TypedDict manages workflow state:

```python
class OrchestratorState(TypedDict):
    # Core query/response
    user_id: str
    query: str
    answer: str | None
    sources: List[dict]
    
    # Intent detection
    intent: str | None           # "greeting" | "faq" | "research"
    detected_intent: str | None  # Block rendering intent
    
    # Multi-step planning
    plan: List[Dict]             # [{tool, input, reason}, ...]
    steps: List[Dict]            # [{tool, input, result}, ...]
    iteration: int
    max_iterations: int
    
    # Block generation (for frontend)
    blocks: List[Dict]           # UI blocks to render
    block_strategy: List[str]    # ["comparison", "table", "sources"]
    
    # Tracing
    trace: List[str]             # Decision log
```

---

## Document Processing Pipeline

### Ingestion Flow

```
Raw Documents (data/raw_docs/)
    ↓
[Loaders] → Convert to LangChain Document objects
    ├─ PDFLoader
    ├─ DocxLoader
    ├─ TextLoader
    └─ MarkdownLoader
    ↓
[Chunker] → Split into manageable pieces
    ├─ Fixed strategy (512 char, 100 overlap)
    └─ Recursive strategy (respects document structure)
    ↓
[Embeddings] → Generate vector representations
    └─ BAAI/bge-large-en-v1.5 (384-dim)
    ↓
[Vector Store] → Index for retrieval
    ├─ FAISS (local, fast)
    └─ ChromaDB (persistent)
```

### Configuration

**Chunking:**
```python
CHUNK_SIZE: int = 512
CHUNK_OVERLAP: int = 100
CHUNKING_STRATEGY: str = "recursive"  # Best for real-world docs
```

**Embeddings:**
```python
EMBEDDING_MODEL_NAME: str = "BAAI/bge-large-en-v1.5"
EMBEDDING_DEVICE: str = "cpu"
EMBEDDING_BATCH_SIZE: int = 32
NORMALIZE_EMBEDDINGS: bool = True
```

**Vector Store:**
```python
VECTORSTORE_TYPE: str = "faiss"  # Options: faiss, chroma
TOP_K: int = 5                    # Retrieve top 5 docs
```

### Usage

Currently manual ingestion via `scripts/ingest_docs.py`:

```bash
python scripts/ingest_docs.py
```

**TODO:** API endpoint to upload + ingest automatically

---

## LLM & Generation

### LLM Configuration

**Provider Support:**
```python
LLM_PROVIDER: str = "cloud"  # Primary option

# Cloud Options:
CLOUD_LLM_PROVIDER: str = "azure_openai"  # Primary
CLOUD_MODEL_NAME: str = "gpt-4o"
CLOUD_API_KEY: str = (env var)
CLOUD_API_BASE: str = (env var)
```

**Current Setup:**
```
Provider:  Azure OpenAI
Model:     gpt-4o (or gpt-4-turbo)
Context:   8K tokens
Max Output: 3000 tokens (increased for reasoning)
Temperature: 0.1 (deterministic)
```

### Prompt Engineering

**RAG Prompt** (`generation/prompt.py`)
```python
template = """
You are an AI Fashion Assistant. Based on the documents provided and the user's question,
provide accurate, styled responses with markdown formatting.

Documents:
{context}

Question: {question}

Instructions:
- Answer based on the provided documents
- If information is missing, say so explicitly
- Format response with markdown for readability
- Include relevant document references

Answer:
"""
```

**Response Format:**
- Markdown-formatted text
- Source attribution (document name, page number)
- Intent tagging for UI block rendering

### Generation Chain

```python
from generation.chain import build_rag_chain

rag_chain = build_rag_chain(llm, retriever)
result = rag_chain.run(query)
# Returns: {"answer": str, "sources": List[dict], "context": List[Document]}
```

---

## Streaming

### Streaming Response Architecture

**Entry Point:**
```python
from orchestrator.streaming.streaming_runner import stream_query

for event in stream_query(user_id, query):
    # Event format: {"type": "...", "data": {...}}
    yield event
```

**Event Types:**
| Type | Payload | When |
|---|---|---|
| `intent` | `{"intent": "greeting"}` | Intent detected |
| `thinking` | `{"step": "Detecting intent..."}` | Progress update |
| `answer` | `{"text": "Hello!"}` | Answer chunk |
| `sources` | `{"sources": [...]}` | Document sources |
| `done` | `{}` | Response complete |

**Frontend Integration:**
```typescript
// Frontend receives these events as Server-Sent Events (SSE)
const eventSource = new EventSource('/chat?query=...');
eventSource.on('answer', (e) => appendMessage(e.data));
```

---

## Vector Store Details

### FAISS Setup (Default)

**Location:** `data/vectorstore/faiss_index`

```python
from vectorstore.faiss_store import FAISSVectorStore

store = FAISSVectorStore()
store.build(documents)        # Build from documents
store.save()                  # Save to disk
store.load()                  # Load from disk

# Retrieval
results = store.similarity_search(query, k=5)
```

**Advantages:**
- Fast similarity search (CPU-optimized)
- No server dependency
- Small memory footprint
- Suitable for up to ~100K documents

### ChromaDB Setup (Alternative)

```python
from vectorstore.chroma_store import ChromaVectorStore

store = ChromaVectorStore()
store.add_documents(documents)

# Retrieval
results = store.similarity_search(query, k=5)
```

**Advantages:**
- Persistent database
- Collection management
- Filtering capabilities
- Suitable for enterprise deployments

---

## Current Limitations & TODOs

### 🔴 High Priority

| Feature | Status | Notes |
|---|---|---|
| **Fashion Intent Detection** | ❌ TODO | Need patterns for fashion queries (outfit, wardrobe, style) |
| **Wardrobe Data Backend** | ❌ TODO | Need database for user wardrobe items |
| **Fashion Block Data** | ❌ TODO | Backend needs to return fashion-specific data structures |
| **Document Upload Integration** | ⚠️ Partial | Upload endpoint exists, ingestion pipeline not hooked |
| **Real Fashion Queries** | ❌ TODO | Currently returns generic document-based answers |

### 🟡 Medium Priority

| Feature | Status | Notes |
|---|---|---|
| **Authentication** | ❌ TODO | No user auth yet (user_id is mock) |
| **Rate Limiting** | ❌ TODO | No rate limits on endpoints |
| **Caching** | ❌ TODO | Could cache common queries |
| **Semantic Search Enhancement** | ⚠️ Partial | Basic search, no advanced filtering |
| **Multi-language Support** | ❌ TODO | Embeddings/prompts are English-only |

### 🟢 Low Priority

| Feature | Status | Notes |
|---|---|---|
| **Web Search Fallback** | ⚠️ Disabled | DuckDuckGo was unreliable, removed |
| **Local LLM Support** | ❌ TODO | Code exists, not tested recently |
| **Metrics/Analytics** | ❌ TODO | No query success rate tracking |
| **A/B Testing Framework** | ❌ TODO | Would help optimize prompts |

---

## Integration with Frontend Quick Actions

### Frontend Quick Actions → Backend Flow

```
Frontend User Clicks: "👗 Create an Outfit"
    ↓
Sends Query: {
  user_id: "demo_user",
  question: "Suggest 3 outfit combinations from my wardrobe for today"
}
    ↓
Backend Processing:
  1. Detector identifies as "fashion_query"
     └─ TODO: Add fashion intent patterns
  2. Router sends to Fashion Handler
     └─ TODO: Implement fashion handler
  3. Fashion Handler:
     - Retrieves user wardrobe items from DB (TODO)
     - Generates outfit suggestions (TODO)
     - Formats response with fashion blocks (TODO)
    ↓
Returns to Frontend:
  {
    answer: "Here are 3 outfit suggestions...",
    detected_intent: "fashion_outfit",
    blocks: [
      {
        type: "OutfitBuilderBlock",
        outfits: [...]
      }
    ]
  }
    ↓
Frontend renders OutfitBuilderBlock component
```

### Required Backend Changes for Fashion

```python
# 1. Update detector.py - Add fashion patterns
FASHION_PATTERNS = [
    r'(outfit|look|wear|style|dress)',
    r'(wardrobe|closet|clothes)',
    r'(weather.*outfit|outfit.*weather)',
    r'(color.*match|match.*color)',
    r'(laundry|wash)',
]

# 2. Create fashion_handler.py (new file)
def fashion_handler(state: OrchestratorState):
    # Get user wardrobe from DB
    wardrobe = get_user_wardrobe(state.user_id)
    
    # Generate appropriate response based on intent
    if "outfit" in state.query.lower():
        return generate_outfit_suggestions(wardrobe)
    elif "weather" in state.query.lower():
        return generate_weather_outfit(wardrobe)
    # ... etc

# 3. Create fashion_db.py (database layer)
class FashionDB:
    def get_user_wardrobe(user_id: str):
        # Query wardrobe items
        pass
    
    def add_wardrobe_item(user_id: str, item: FashionItem):
        # Add new item to wardrobe
        pass
```

### Block Generation for Fashion

```python
def build_fashion_blocks(response, intent):
    blocks = []
    
    if intent == "outfit":
        blocks.append({
            "type": "OutfitBuilderBlock",
            "outfits": response.suggestions
        })
    elif intent == "weather_outfit":
        blocks.append({
            "type": "WeatherCardBlock",
            "weather": response.weather_data,
            "recommendations": response.outfit_recs
        })
    elif intent == "color_match":
        blocks.append({
            "type": "ColorMatchBlock",
            "color": response.target_color,
            "items": response.matching_items
        })
    
    return blocks
```

---

## Configuration Reference

### Environment Variables (.env)

```bash
# LLM Configuration
CLOUD_LLM_PROVIDER=azure_openai
CLOUD_MODEL_NAME=gpt-4o
CLOUD_API_KEY=your_api_key_here
CLOUD_API_BASE=https://your-resource.openai.azure.com/
CLOUD_API_VERSION=2024-02-15-preview

# Optional: Local LLM (fallback)
LLM_DEVICE=cpu

# Vector Store
VECTORSTORE_TYPE=faiss
TOP_K=5

# Embeddings
EMBEDDING_DEVICE=cpu
```

### Python Configuration

Edit `backend/config/settings.py`:

```python
class Settings(BaseSettings):
    # Paths
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 100
    
    # Embeddings
    EMBEDDING_MODEL_NAME: str = "BAAI/bge-large-en-v1.5"
    
    # LLM
    MAX_NEW_TOKENS: int = 3000
    TEMPERATURE: float = 0.1
```

---

## Running the Backend

### Development

```bash
cd backend
python -m pip install -r requirements.txt
python main.py

# Server available at: http://localhost:8000
# Docs at: http://localhost:8000/docs (Swagger UI)
```

### Production

```bash
gunicorn api.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Testing the API

```bash
# Test health
curl http://localhost:8000/

# Test chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "question": "Hello"}'

# View API docs
# Open: http://localhost:8000/docs
```

---

## Next Steps for Fashion Integration

### Phase 1: Intent Detection (1 day)
- [ ] Add fashion patterns to detector.py
- [ ] Test fashion query classification
- [ ] Verify no false positives

### Phase 2: Wardrobe Backend (2-3 days)
- [ ] Design FashionItem database schema
- [ ] Create fashion_db.py layer
- [ ] Implement wardrobe CRUD operations
- [ ] Add mock wardrobe data for testing

### Phase 3: Fashion Handlers (3-5 days)
- [ ] Implement outfit suggestion logic
- [ ] Implement weather-based outfit logic
- [ ] Implement color matching logic
- [ ] Add confidence scoring

### Phase 4: Block Generation (2-3 days)
- [ ] Wire orchestrator to generate fashion blocks
- [ ] Map fashion intents to block types
- [ ] Format data for frontend components
- [ ] Test with frontend rendering

### Phase 5: Testing & Polish (1-2 days)
- [ ] End-to-end testing with frontend
- [ ] Performance optimization
- [ ] Error handling and edge cases
- [ ] Documentation

---

## Summary

**Current State:**
- ✅ FastAPI framework with streaming
- ✅ LangGraph orchestration engine
- ✅ Intent detection (greeting/faq/research)
- ✅ RAG pipeline (document retrieval + LLM)
- ✅ Multi-step query handling
- ⚠️ Fashion features stubbed, not implemented

**Ready for:**
- Document-based Q&A
- Research queries
- General chat

**Not ready for:**
- Fashion-specific responses
- Wardrobe management
- Outfit suggestions
- User data persistence

**To add fashion support:**
- Extend detector with fashion patterns
- Build wardrobe database layer
- Implement outfit generation logic
- Wire orchestrator to fashion handlers
- Generate appropriate UI blocks

---

**Document Created:** April 2026  
**For:** AI Fashion Assistant Frontend Integration  
**Prepared by:** Backend Team
