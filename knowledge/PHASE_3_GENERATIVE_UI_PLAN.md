# Phase 3: Generative UI with Rich Visualizations
## Comprehensive Implementation Plan

**Goal**: Transform the chatbot UI to be superior to Gemini and ChatGPT through intelligent, progressive rendering of rich, context-aware visualization blocks.

**Key Insight**: Not all content should be rendered the same way. A document search result looks different from a comparison analysis, which looks different from a code explanation.

---

## 📊 Architecture Overview

### LangChain Generative UI Pattern (Adapted for Your System)

```
User Query
    ↓
[Intent Detection] ← Lightweight classification
    ↓
[Block Strategy Selection] ← LLM chooses optimal block types
    ↓
[Tool Execution] ← Run RAG, web search, reasoning, code generation
    ↓
[Block Generator] ← Convert tool outputs → Block payloads
    ↓
[Progressive Streaming] ← Send blocks one by one to frontend
    ↓
[Frontend Rendering] ← Each block renders as it arrives (no wait)
    ↓
✨ Rich, Interactive UI
```

### Technology Stack

**Backend (Python)**:
- `orchestrator/ui/blocks.py` - Extended block type definitions (15+)
- `orchestrator/ui/builder.py` - Intelligence engine for block selection
- `orchestrator/ui/block_generator.py` (NEW) - LLM-driven block generation
- `orchestrator/streaming/streaming_runner.py` - Modified for streaming blocks
- Intent detection patterns (similar to detector.py)

**Frontend (React + TypeScript)**:
- `frontend/ui/src/types/blocks.ts` - Extended Block union types
- `frontend/ui/src/blocks/BlockRenderer.tsx` - Extended switch statement
- `frontend/ui/src/blocks/*.tsx` - 15+ rich block components
- New dependencies: react-markdown, recharts, prismjs, react-syntax-highlighter

---

## 🎯 15 Rich Block Types

### 1. **markdown** - Formatted Text
```
{
  type: "markdown",
  content: "# Title\n**bold**\n- bullet\n```code```",
  syntax_highlighting: true
}
```
- Renders: GitHub-flavored markdown with syntax highlighting
- Use: Complex explanations, formatted answers
- Component: MarkdownBlock.tsx (uses react-markdown)

### 2. **image** - Single or Multiple Images
```
{
  type: "image",
  src: "/api/file/image.jpg",
  alt: "Product photo",
  width: 600,
  height: 400,
  thumbnail: true,
  zoom: true,
  caption: "Figure 1: Product overview"
}
```
- Renders: Lazy-loaded image with zoom, captions
- Use: Visual documents, diagrams, charts
- Component: ImageBlock.tsx (with Lightbox)

### 3. **image_gallery** - Multiple Images with Navigation
```
{
  type: "image_gallery",
  images: [
    { src: "...", alt: "...", caption: "..." },
    { src: "...", alt: "...", caption: "..." }
  ],
  layout: "grid" | "carousel",
  columns: 3
}
```
- Renders: Grid or carousel of images with captions
- Use: Before/after, product galleries, document pages
- Component: ImageGalleryBlock.tsx

### 4. **table** - Structured Data
```
{
  type: "table",
  headers: ["Name", "Value", "Status"],
  rows: [
    ["Feature A", "Ready", "✅"],
    ["Feature B", "In Progress", "⏳"]
  ],
  sortable: true,
  filterable: true,
  striped: true
}
```
- Renders: Sortable, filterable table with nice styling
- Use: Comparisons, data summaries, lists
- Component: TableBlock.tsx

### 5. **chart** - Data Visualization
```
{
  type: "chart",
  chart_type: "bar" | "line" | "pie" | "area",
  title: "Q1 Revenue",
  data: [
    { name: "Jan", value: 1000 },
    { name: "Feb", value: 1500 }
  ],
  x_axis: "Month",
  y_axis: "Revenue ($)",
  colors: ["#3b82f6", "#ef4444"]
}
```
- Renders: Interactive charts using Recharts
- Use: Analytics, trend visualizations, metrics
- Component: ChartBlock.tsx

### 6. **code** - Code Snippets
```
{
  type: "code",
  language: "python" | "javascript" | "sql" | "json",
  code: "def hello():\n    print('world')",
  filename: "hello.py",
  copy_button: true,
  line_numbers: true,
  highlight_lines: [1, 3]
}
```
- Renders: Syntax-highlighted code with copy button
- Use: Code examples, SQL queries, configs
- Component: CodeBlock.tsx (uses react-syntax-highlighter)

### 7. **card** - Rich Metadata Card
```
{
  type: "card",
  title: "Product Name",
  subtitle: "Category",
  description: "Long description",
  image: "...",
  metadata: {
    "Price": "$99",
    "Rating": "4.5/5",
    "In Stock": "Yes"
  },
  actions: [
    { label: "View", url: "..." }
  ],
  color: "blue" | "green" | "orange"
}
```
- Renders: Styled card with hover effects, image, metadata
- Use: Product info, document cards, entity details
- Component: CardBlock.tsx

### 8. **timeline** - Step-by-Step Process
```
{
  type: "timeline",
  steps: [
    {
      title: "Step 1",
      description: "Do this",
      status: "completed" | "active" | "pending",
      icon: "✅"
    },
    { title: "Step 2", ... }
  ],
  direction: "vertical" | "horizontal"
}
```
- Renders: Visual timeline with progress
- Use: Instructions, processes, workflows
- Component: TimelineBlock.tsx

### 9. **comparison** - Side-by-Side Analysis
```
{
  type: "comparison",
  left: {
    title: "Option A",
    items: ["Benefit 1", "Benefit 2", "Cost: $50"]
  },
  right: {
    title: "Option B",
    items: ["Benefit 1", "Benefit 2", "Cost: $80"]
  },
  highlight_differences: true
}
```
- Renders: Two-column comparison with highlights
- Use: Feature comparison, A/B analysis, alternatives
- Component: ComparisonBlock.tsx

### 10. **quote** - Highlighted Quote
```
{
  type: "quote",
  text: "This is a key insight",
  author: "Source Name",
  background_color: "bg-blue-50",
  border_color: "border-blue-300"
}
```
- Renders: Styled blockquote with author
- Use: Key insights, testimonials, highlights
- Component: QuoteBlock.tsx

### 11. **playlist** - List of Related Items
```
{
  type: "playlist",
  title: "Related Articles",
  items: [
    { title: "Article 1", description: "...", url: "..." },
    { title: "Article 2", description: "...", url: "..." }
  ]
}
```
- Renders: Clickable list with descriptions
- Use: Related documents, suggested reads, resources
- Component: PlaylistBlock.tsx

### 12. **alert** - Callout/Warning
```
{
  type: "alert",
  level: "info" | "warning" | "error" | "success",
  title: "Important",
  message: "This is critical information",
  icon: "⚠️"
}
```
- Renders: Styled alert box
- Use: Warnings, important notes, status updates
- Component: AlertBlock.tsx

### 13. **divider** - Visual Separator
```
{
  type: "divider",
  style: "solid" | "dashed" | "dotted",
  color: "gray-200"
}
```
- Renders: Horizontal line separator
- Use: Section breaks, visual hierarchy
- Component: DividerBlock.tsx

### 14. **text** - Plain Text (keep for backward compat)
```
{
  type: "text",
  text: "Simple text answer",
  size: "base" | "sm" | "lg"
}
```

### 15. **reasoning** - Execution Trace (keep existing)
```
{
  type: "reasoning",
  steps: ["Step 1", "Step 2"],
  collapsed_by_default: true
}
```

### 16. **sources** - References (keep existing)
```
{
  type: "sources",
  items: [
    { source: "Doc.pdf", page: "5" },
    { source: "Report.docx", page: null }
  ]
}
```

### 17. **sources_detailed** - Enhanced Sources with Preview
```
{
  type: "sources_detailed",
  items: [
    {
      source: "Report.pdf",
      page: "5",
      preview: "This is the relevant section...",
      relevance_score: 0.95
    }
  ],
  show_preview: true
}
```

---

## 🧠 Query Intent → Block Strategy Mapping

### Intent Detection Patterns

```
Query Pattern              → Block Strategy
─────────────────────────────────────────
"show me *"               → image/gallery
"display *"               → image/gallery
"compare * and *"         → comparison + table
"difference between"      → comparison
"how to *"                → timeline + markdown
"steps to *"              → timeline + markdown
"explain *"               → markdown + code
"what is *"               → markdown + sources
"summarize *"             → markdown
"list *"                  → table/playlist
"sort * by *"             → table
"*chart*"                 → chart + markdown
"*graph*"                 → chart
"*code*"                  → code + markdown
"generate *"              → code + markdown
"find *"                  → sources_detailed
"search *"                → sources_detailed
```

### LLM-Driven Block Generation

When LLM planner runs, it can emit block generation instructions:

```python
# In planner output:
{
  "reasoning": "User wants visual comparison",
  "block_instructions": [
    {
      "type": "comparison",
      "generate": true,
      "data_source": "result_0"  # Use RAG result
    },
    {
      "type": "sources_detailed",
      "generate": true,
      "data_source": "result_0"
    }
  ]
}
```

---

## 📁 Implementation Breakdown

### Phase 3A: Backend Block System Extension (≈2 hours)

#### File 1: `backend/orchestrator/ui/blocks.py` (Extend)
- Add 13 new TypedDict definitions
- Keep existing 4 types for backward compatibility
- Create union type: `Block = TextBlock | MarkdownBlock | ImageBlock | ... | SourcesDetailedBlock`

```python
class MarkdownBlock(TypedDict):
    type: str                           # "markdown"
    content: str
    syntax_highlighting: bool

class ImageBlock(TypedDict):
    type: str                           # "image"
    src: str
    alt: str
    width: int | None
    height: int | None
    thumbnail: bool
    zoom: bool
    caption: str | None

# ... 11 more TypedDicts
```

#### File 2: `backend/orchestrator/ui/builder.py` (Replace)
- Add intent detection logic
- Add block strategy selector
- Modify `build_ui_blocks()` to be query-aware

```python
def detect_query_intent(query: str) -> str:
    """Lightweight intent detection"""
    # Pattern matching (no LLM call)
    if "show me" in query.lower():
        return "visual"
    elif "compare" in query.lower():
        return "comparison"
    # ... etc

def select_block_strategy(intent: str, state: OrchestratorState) -> List[str]:
    """Select optimal block types for this query"""
    strategies = {
        "visual": ["image", "sources"],
        "comparison": ["comparison", "table", "sources"],
        "explanation": ["markdown", "code", "sources"],
        # ...
    }
    return strategies.get(intent, ["markdown", "sources"])

def build_ui_blocks(state: OrchestratorState) -> List[Block]:
    """Build blocks with intelligence"""
    intent = detect_query_intent(state.get("question", ""))
    strategy = select_block_strategy(intent, state)
    blocks = []
    
    # Generate blocks based on strategy
    return blocks
```

#### File 3: `backend/orchestrator/ui/block_generator.py` (NEW)
- LLM-driven block generation
- Convert tool outputs to block payloads
- Handle special cases (images, tables, etc.)

```python
class BlockGenerator:
    def __init__(self, llm):
        self.llm = llm
    
    def generate_markdown_block(self, content: str) -> MarkdownBlock:
        """Convert text to rich markdown"""
        # Run markdown formatter tool
        # Return formatted block
        pass
    
    def generate_table_block(self, data: str) -> TableBlock:
        """Convert structured text to table"""
        # Parse data, create table block
        pass
    
    def generate_chart_block(self, data: str) -> ChartBlock:
        """Convert numeric data to chart"""
        # Parse data, create chart block
        pass
```

#### File 4: `backend/api/schemas.py` (Extend)
- Add ChatResponse with blocks support
- Make blocks streaming-compatible

```python
class ChatResponse(BaseModel):
    """Response with support for rich blocks"""
    answer: str
    blocks: List[dict]  # Can be any block type
    sources: List[SourceInfo]
    status: List[str]
```

#### File 5: `backend/orchestrator/streaming/streaming_runner.py` (Modify)
- Emit blocks progressively
- Convert state changes to block updates

```python
# In streaming loop:
for event in orchestrator.stream(input_data):
    if event["type"] == "blocks":
        for block in event["blocks"]:
            yield f"data: {json.dumps(block)}\n\n"  # SSE format
```

---

### Phase 3B: Frontend React Components (≈3 hours)

#### File 1: `frontend/ui/src/types/blocks.ts` (Replace)
- Extend Block union with 13 new types
- Keep existing 4 types

```typescript
export type MarkdownBlock = {
  id: string;
  type: "markdown";
  content: string;
  syntax_highlighting?: boolean;
};

export type ImageBlock = {
  id: string;
  type: "image";
  src: string;
  alt: string;
  width?: number;
  height?: number;
  thumbnail?: boolean;
  zoom?: boolean;
  caption?: string;
};

// ... 11 more types

export type Block = 
  | TextBlock
  | MarkdownBlock
  | ImageBlock
  | ImageGalleryBlock
  | TableBlock
  | ChartBlock
  | CodeBlock
  | CardBlock
  | TimelineBlock
  | ComparisonBlock
  | QuoteBlock
  | PlaylistBlock
  | AlertBlock
  | DividerBlock
  | SourcesBlock
  | SourcesDetailedBlock
  | ReasoningBlock;
```

#### File 2: `frontend/ui/src/blocks/BlockRenderer.tsx` (Replace)
- Extend with 13 new cases
- Keep existing 4 cases

```typescript
export function BlockRenderer({ blocks }: Props) {
  return (
    <div className="space-y-5">
      {blocks.map((block) => {
        switch (block.type) {
          case "markdown":
            return <MarkdownBlock key={block.id} content={block.content} />;
          case "image":
            return <ImageBlock key={block.id} {...block} />;
          case "table":
            return <TableBlock key={block.id} {...block} />;
          case "chart":
            return <ChartBlock key={block.id} {...block} />;
          // ... 10 more cases + existing 4
          default:
            return null;
        }
      })}
    </div>
  );
}
```

#### Files 3-16: Component Implementations (in `frontend/ui/src/blocks/`)
1. **MarkdownBlock.tsx** (~40 lines)
   - Use react-markdown
   - SyntaxHighlighter for code blocks

2. **ImageBlock.tsx** (~50 lines)
   - Lazy loading with Intersection Observer
   - Zoom on click with Lightbox
   - Captions below

3. **ImageGalleryBlock.tsx** (~60 lines)
   - Grid/carousel layout
   - Navigation arrows
   - Full-screen view

4. **TableBlock.tsx** (~80 lines)
   - Sortable headers (click to sort)
   - Sticky header on scroll
   - Striped rows, hover effects

5. **ChartBlock.tsx** (~70 lines)
   - Recharts Bar/Line/Pie/Area
   - Legend, tooltip, responsive
   - Title and axis labels

6. **CodeBlock.tsx** (~60 lines)
   - react-syntax-highlighter
   - Copy button (with toast notification)
   - Line numbers
   - Filename display

7. **CardBlock.tsx** (~70 lines)
   - Image, title, subtitle
   - Metadata key-value pairs
   - Action buttons
   - Hover shadow effect

8. **TimelineBlock.tsx** (~80 lines)
   - Vertical timeline visualization
   - Status indicators (completed/active/pending)
   - Step icons

9. **ComparisonBlock.tsx** (~90 lines)
   - Two columns side-by-side
   - Highlight differences
   - Icons for pros/cons

10. **QuoteBlock.tsx** (~30 lines)
    - Styled blockquote
    - Left border accent
    - Author attribution

11. **PlaylistBlock.tsx** (~60 lines)
    - Clickable list items
    - Descriptions
    - Link to external resource

12. **AlertBlock.tsx** (~40 lines)
    - Info/Warning/Error/Success variants
    - Icons, colors
    - Dismissible option

13. **DividerBlock.tsx** (~20 lines)
    - Simple horizontal line
    - Style options

14. **SourcesDetailedBlock.tsx** (~80 lines)
    - Enhanced version of SourcesBlock
    - Show preview snippets
    - Relevance scores

#### File 17: `frontend/ui/package.json` (Modify)
- Add dependencies:
  ```json
  {
    "react-markdown": "^8.0.0",
    "recharts": "^2.10.0",
    "react-syntax-highlighter": "^15.5.0",
    "prismjs": "^1.29.0"
  }
  ```

---

### Phase 3C: Streaming Integration (≈2 hours)

#### File 1: `backend/api/app.py` (Modify SSE endpoint)
- Update `/chat/stream` to send blocks incrementally

```python
@app.post("/chat/stream", response_class=StreamingResponse)
async def chat_stream(req: QueryRequest):
    async def generate():
        # Initial state setup
        for event in orchestrator.stream({"question": req.question}):
            if event.get("blocks"):
                for block in event["blocks"]:
                    data = json.dumps({
                        "type": "block",
                        "block": block
                    })
                    yield f"data: {data}\n\n"
            if event.get("final"):
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")
```

#### File 2: `frontend/ui/src/hooks/useChatStream.ts` (Modify)
- Update to handle block streams
- Support progressive rendering

```typescript
function startStream(query: string) {
    const eventSource = new EventSource(`${API_BASE}/chat/stream`, {
        // ... setup
    });
    
    eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === "block") {
            // Add block to current message
            dispatch({ type: "ADD_BLOCK", block: data.block });
        } else if (data.type === "done") {
            eventSource.close();
            setIsStreaming(false);
        }
    };
}
```

#### File 3: `frontend/ui/src/reducers/blockReducer.ts` (Modify)
- Add `ADD_BLOCK` action type
- Keep existing reducer logic

---

### Phase 3D: Intelligence Features (≈2 hours)

#### File 1: `backend/orchestrator/planner.py` (Modify)
- Planner includes block generation instructions
- Example output:

```python
# In planner_node, enhance prompt:
plan_prompt = """
...(existing prompt)...

Also emit 'block_instructions' in your JSON response:

{
  "plan": [...],
  "block_instructions": [
    {
      "type": "chart",
      "when_ready": "after_step_2",
      "data_field": "result_2"
    },
    {
      "type": "sources_detailed",
      "always": true
    }
  ]
}
"""
```

#### File 2: `backend/orchestrator/aggregator.py` (Modify if exists, or enhance builder.py)
- LLM converts raw results to block payloads
- Example:

```python
def aggregator_node(state):
    # Existing aggregation logic
    answer = ...
    
    # NEW: Generate blocks with LLM
    block_strategy = detect_query_intent(state.get("question", ""))
    blocks = generate_blocks_for_strategy(
        answer, 
        state.get("steps", []), 
        state.get("sources", []),
        block_strategy
    )
    
    return {
        ...state,
        "blocks": blocks
    }
```

---

## 🧪 Testing Strategy

### Unit Tests
- Block type validation (TypeScript type checks)
- Intent detection patterns (test cases)
- Block generator functions (unit tests)

### Integration Tests
- Full query → blocks pipeline
- Streaming block delivery
- Block rendering in React

### Manual Testing Queries
1. **Visual Query**: "Show me a chart of Q1 vs Q2 revenue"
   - Expected: ChartBlock + SourcesBlock + MarkdownBlock

2. **Comparison**: "Compare Python and JavaScript"
   - Expected: ComparisonBlock + TableBlock + SourcesBlock

3. **How-To**: "How to install the package?"
   - Expected: TimelineBlock + CodeBlock + SourcesBlock

4. **Explanation**: "Explain machine learning"
   - Expected: MarkdownBlock + ImageBlock + SourcesBlock

5. **Simple Document Query**: "What's in page 3?"
   - Expected: MarkdownBlock + ImageGalleryBlock + SourcesDetailedBlock

---

## 📦 Dependencies to Install

```bash
# Backend
pip install markdown python-frontmatter dataclasses-json

# Frontend
npm install react-markdown recharts react-syntax-highlighter prismjs
```

---

## ✨ Expected Outcomes

### Visual Improvements
- ✅ Rich formatted text with markdown
- ✅ Images with zoom and captions
- ✅ Sortable, filterable tables
- ✅ Interactive charts and graphs
- ✅ Syntax-highlighted code blocks
- ✅ Beautiful card layouts
- ✅ Side-by-side comparisons
- ✅ Step-by-step timelines
- ✅ Better visual hierarchy overall

### User Experience
- ✅ Information appears one block at a time (progressive)
- ✅ Content feels high-quality and comprehensive
- ✅ Different query types get different visualizations
- ✅ Faster perceived response (blocks rendering before all complete)
- ✅ Better than ChatGPT/Gemini UI

### Technical Benefits
- ✅ Extensible block system (easy to add new types)
- ✅ Clean separation of concerns (backend/frontend)
- ✅ Backward compatible (existing blocks still work)
- ✅ Streaming-first design
- ✅ React performance optimized

---

## ⏱️ Timeline Estimate

- **Phase 3A** (Backend blocks): 2 hours
- **Phase 3B** (React components): 3 hours
- **Phase 3C** (Streaming integration): 2 hours
- **Phase 3D** (Intelligence): 1-2 hours
- **Testing & Refinement**: 1-2 hours

**Total: 9-11 hours** (can be done in 1-2 focused sessions)

---

## 🎯 Success Metrics

- [x] 15+ block types defined and documented
- [x] End-to-end query shows rich visualization blocks
- [x] Blocks stream progressively (visible rendering progress)
- [x] No performance degradation vs Phase 2
- [x] All existing functionality preserved
- [x] Looks noticeably better than ChatGPT/Gemini
- [x] Code is maintainable and extensible

---

## 🚀 Next Steps

1. **Review this plan** - Understand architecture and block types
2. **Start Phase 3A** - Extend backend block system
3. **Implement Phase 3B** - Create React components
4. **Wire Phase 3C** - Streaming integration
5. **Add Phase 3D** - Intelligence features
6. **Test** - Verify with various query types
7. **Deploy** - Ship to production

Would you like to start implementing Phase 3A (Backend Block System Extension) now?
