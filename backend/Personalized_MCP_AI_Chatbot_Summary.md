# 📘 Project Summary Report  
## Personalized Multimodal AI Chatbot with MCP-Orchestrated Intelligence

---

## 1️⃣ Product Vision

We are building a **personalized AI chatbot product**, not just a demo, that helps users in daily life through **modular, tool-driven intelligence**.

### Core Idea
A chatbot where:
- Users **select and plug in MCPs (Model/Capability Providers)** like:
  - WearDoor MCP (wardrobe & outfit planning)
  - Travel / Vacation Planner MCP
  - RAG Document QA MCP
  - Web Search MCP
  - Future: DevOps MCP, Coding MCP, Recommendation MCP, etc.
- The system **decides dynamically** which MCP(s) to use per query
- The system **explains its decisions** (without leaking chain-of-thought)
- Responses are **multimodal** (text, images, cards)
- UI is **generative**, not static

End goal:  
> A real, extensible AI product that can later scale to mobile apps and advanced multimodal features.

---

## 2️⃣ Target Build Strategy

### Phase Approach
We are intentionally building a **Slim MVP first**, then extending into a long-term product.

### MVP Goals
- Fast to build (4–5 weeks)
- Strong portfolio value
- Architecturally correct
- Extensible (no rewrites later)

---

## 3️⃣ MVP Scope (Slim & Focused)

### ✅ Included in MVP
- FastAPI backend  
- ReactJS frontend (not Streamlit)  
- MCP Orchestrator  
- Intent classification & routing  
- RAG Document QA MCP  
- Web Search fallback MCP  
- WearDoor MCP (Lite version)  
- Generative UI system  
- Decision / reasoning trace UI  
- Configurable LLMs (local or cloud via LangChain)

### ❌ Explicitly Deferred (Post-MVP)
- Mobile app  
- Real-time AR try-on  
- Photorealistic face cloning  
- Many MCPs at once  
- Perfect virtual try-on  
- Social features  

---

## 4️⃣ MCP-Based Architecture (Key Design Choice)

### MCP Concept
Each MCP is a **pluggable capability/tool** with:
- Clear input/output schema
- Domain-specific logic
- Replaceable implementation

### MVP MCPs
1. **RAG MCP**
   - Query uploaded documents
   - Vector DB (FAISS / Chroma)
   - Local or cloud embeddings

2. **Web Search MCP**
   - Used when RAG fails
   - Acts as fallback

3. **WearDoor MCP (Lite)**
   - User wardrobe metadata
   - Rule-based + LLM outfit planning
   - Optional static images

### Orchestration Logic
```
User Query
 → Intent Detection
 → MCP Selection
 → MCP Execution
 → UI Schema Generation
 → Frontend Rendering
```

---

## 5️⃣ Generative UI (Critical Design)

### Why Generative UI?
Static UI cannot scale for:
- Multiple MCPs
- Multimodal responses
- Complex reasoning paths

### Design Principle
> **LLMs generate structured data, not UI code.**

### Backend Output
The backend returns a **UI schema (JSON)** containing:
- `response_type`
- `blocks[]` (typed UI blocks)
- `reasoning_steps`

### MVP UI Blocks
- `text`
- `reasoning`
- `list`
- `outfit_card`
- `image_gallery`

Frontend:
- Maps `block.type → React component`
- Fully safe and deterministic

---

## 6️⃣ Decision / Thinking Trace

We explicitly show:
- Which MCP was chosen
- Why fallback occurred
- High-level reasoning steps

We **do NOT expose chain-of-thought**, only structured reasoning summaries.

---

## 7️⃣ WearDoor MCP (Lite – MVP Version)

### What It Does
- Stores wardrobe items (initially metadata-first)
- Matches outfits based on:
  - Weather
  - Location
  - Duration
  - Cultural context
- Produces:
  - Outfit plans
  - Optional image previews (avatar / static)

### Advanced Try-On
- Planned post-MVP
- Avatar-based first
- Photorealistic later (opt-in, privacy-safe)

---

## 8️⃣ UI & Auth Decisions

- ReactJS web app  
- Google OAuth login (email optional later)  
- Chat-style interface  
- MCP selector panel  
- Collapsible reasoning panel  
- Card-based multimodal responses  

---

## 9️⃣ Timeline (Slim MVP)

| Phase | Duration |
|------|----------|
| MCP Orchestrator & Routing | 5–6 days |
| RAG + Web Search MCP | 5–6 days |
| WearDoor MCP Lite | 5–6 days |
| React Generative UI | 5–7 days |
| Polish & Docs | 3–5 days |

**Total:** ~4–5 weeks (solo engineer, focused)

---

## 🔟 Long-Term Product Vision (Post-MVP)

- Advanced virtual try-on  
- Mobile apps  
- Voice interface  
- MCP marketplace  
- Personal recommendation engine  
- Privacy-first personalization  
- Multimodal reasoning across domains  

---

## 1️⃣1️⃣ Current Status / Next Step

We paused **before implementation** to:
- Lock architecture
- Preserve context
- Avoid scope creep

### Possible Resume Points
- MCP Orchestrator contracts  
- Generative UI schema  
- MCP → UI normalization layer  
- FastAPI backend skeleton  

---

## 🧠 Resume Instruction

To resume later, paste this file and say:

> “Continue from \<chosen section\>”
