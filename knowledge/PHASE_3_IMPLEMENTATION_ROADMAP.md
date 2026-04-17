# Phase 3: Implementation Roadmap

**Status**: ✅ Brainstorming Complete - Ready to Implement  
**Created**: April 5, 2026  
**Estimated Duration**: 9-11 hours  
**Complexity**: Medium-High (15+ components, ~1000 lines of code)

---

## 📚 Documentation Map

You now have **4 comprehensive documents** to guide implementation:

### 1. **PHASE_3_SUMMARY.md** ← Start Here!
- High-level overview
- Competitive comparison
- Quick reference for decisions
- **Read time**: 15 minutes

### 2. **PHASE_3_BRAINSTORMING.md** ← Big Picture
- Deep architectural insights
- Data flow diagrams
- Implementation phases breakdown
- Technical deep dives with code examples
- **Read time**: 30-45 minutes

### 3. **PHASE_3_GENERATIVE_UI_PLAN.md** ← Implementation Bible
- Complete technical specification
- All 15+ block types detailed
- File-by-file implementation breakdown
- Line-by-line code structure
- Testing strategy
- **Read time**: 45-60 minutes

### 4. **PHASE_3_IMPLEMENTATION_ROADMAP.md** ← This Document
- Checklist-style action items
- Recommended implementation order
- GitHub-style tasks
- Progress tracking
- **Read time**: 10 minutes

---

## 🎯 High-Level Strategy

### What We're Building

**Generative UI**: A system where different types of queries automatically render with different visualizations.

**Current State**: Generic text + 4 basic blocks  
**Target State**: Intent-aware rendering with 15+ rich block types + progressive streaming

### Architecture Principle

```
Same Orchestrator (Phase 1-2) 
    ↓
+ Smart Block Generation (Phase 3A)
    ↓
+ Rich React Components (Phase 3B)
    ↓
+ Progressive Streaming (Phase 3C)
    ↓
+ Intelligent Selection (Phase 3D)
    ↓
= Superior UI (Better than ChatGPT)
```

---

## 📋 Implementation Checklist

### Phase 3A: Backend Block System (2 hours)

#### Tasks

- [ ] **Understand current block structure** (5 min)
  - Read `orchestrator/ui/blocks.py` (current 4 types)
  - Read `orchestrator/ui/builder.py` (current generation)
  - Check `api/schemas.py` for QueryResponse

- [ ] **Create intent detector** (30 min)
  - File: `orchestrator/ui/intent_detector.py`
  - Implement pattern matching for 7 intents
  - Test with 20+ sample queries
  - Expected: None of intents should cost LLM tokens

- [ ] **Extend blocks.py** (45 min)
  - Add 13 new TypedDict definitions
  - Keep existing 4 for backward compatibility
  - Update union type: `Block = ...`
  - Validate TypeScript can import all types

- [ ] **Create block_generator.py** (45 min)
  - Implement `BlockGenerator` class
  - Methods: `generate_*_block()` for each type
  - Handle edge cases (empty data, missing fields)
  - Add logging/debugging output

- [ ] **Enhance builder.py** (30 min)
  - Add `detect_query_intent()` function
  - Add `select_block_strategy()` function
  - Update `build_ui_blocks()` to use intelligence
  - Test with sample queries

- [ ] **Update orchestrator state** (15 min)
  - Add `blocks: List[Block]` field to OrchestratorState
  - Initialize new field with empty list
  - Ensure backward compatibility

- [ ] **Validate Phase 3A** (15 min)
  - All imports work
  - No TypeScript compilation errors
  - Intent detection works for test cases

**Deliverable**: Backend can classify queries and generate block objects

---

### Phase 3B: React Components (3 hours)

#### Frontend Dependencies

- [ ] **Install packages** (2 min)
  ```bash
  cd frontend/ui
  npm install react-markdown recharts react-syntax-highlighter prismjs
  ```

#### Core Files

- [ ] **Extend types/blocks.ts** (20 min)
  - Import Block types from Python types
  - Create TypeScript equivalents for all 15+ types
  - Test compilation with `npm run build`

- [ ] **Update BlockRenderer.tsx** (15 min)
  - Add 13 new cases to switch statement
  - Import all new components
  - Test that all paths compile

#### Component Implementation (~ 60 min total)

For each component, implement in this order:

- [ ] **MarkdownBlock.tsx** (10 min)
  - Use react-markdown
  - Add GFM support (tables, strikethrough)
  - Simple - good learning first component

- [ ] **ImageBlock.tsx** (15 min)
  - Lazy loading
  - Zoom on click (use simple modal)
  - Caption below image

- [ ] **TableBlock.tsx** (15 min)
  - Sortable headers (click to sort)
  - Striped rows
  - Horizontal scroll on mobile

- [ ] **CodeBlock.tsx** (10 min)
  - Syntax highlighting (prismjs)
  - Copy button with toast
  - Line numbers

- [ ] **ChartBlock.tsx** (15 min)
  - Use Recharts
  - Support Bar/Line/Pie/Area
  - Tooltip and legend

Then implement remaining 9 components:
- [ ] ImageGalleryBlock.tsx (carousel)
- [ ] ComparisonBlock.tsx (side-by-side)
- [ ] TimelineBlock.tsx (vertical steps)
- [ ] CardBlock.tsx (metadata)
- [ ] QuoteBlock.tsx (blockquote)
- [ ] PlaylistBlock.tsx (links list)
- [ ] AlertBlock.tsx (callout)
- [ ] DividerBlock.tsx (line)
- [ ] SourcesDetailedBlock.tsx (enhanced sources)

**Deliverable**: 14 React components, all rendering without errors

---

### Phase 3C: Streaming Integration (2 hours)

#### Backend

- [ ] **Modify streaming_runner.py** (30 min)
  - Emit blocks progressively
  - Convert blocks to JSON SSE format
  - Test streaming with sample query

- [ ] **Update api/app.py** (20 min)
  - Modify `/chat/stream` endpoint
  - Send blocks in SSE format
  - Handle block generation in streaming context

#### Frontend

- [ ] **Update useChatStream.ts** (30 min)
  - Parse BLOCK events in SSE stream
  - Call blockReducer.dispatch() for each block
  - Handle completion signal

- [ ] **Update blockReducer.ts** (10 min)
  - Add `ADD_BLOCK` action type
  - Update state to append blocks
  - Keep RESET action for new message

- [ ] **Test streaming** (20 min)
  - Send a query, watch blocks stream in
  - Verify blocks render as they arrive
  - Check browser console for errors

**Deliverable**: Blocks stream from backend and render progressively on frontend

---

### Phase 3D: Intelligence Features (1-2 hours)

#### Block Instruction Emission

- [ ] **Enhance planner prompt** (20 min)
  - Instruct LLM to emit `block_instructions`
  - Provide examples of format
  - Test with sample queries

- [ ] **Parse block instructions** (15 min)
  - Extract from planner output
  - Validate structure
  - Pass to aggregator

#### LLM-Driven Block Generation

- [ ] **Enhance aggregator** (30 min)
  - Read block_instructions from plan
  - Call LLM: "Convert this data to blocks"
  - Generate block objects from LLM output
  - Handle edge cases

- [ ] **Tool output → block mapping** (20 min)
  - RAG results → MarkdownBlock
  - Numeric data → ChartBlock
  - Structured data → TableBlock
  - Lists → PlaylistBlock
  - etc.

- [ ] **Test intelligence** (20 min)
  - Query: "Compare X and Y" → gets ComparisonBlock ✓
  - Query: "How to?" → gets TimelineBlock ✓
  - Query: "Show me revenue" → gets ChartBlock ✓

**Deliverable**: System intelligently selects and generates appropriate blocks

---

## 🔧 Implementation Order (Recommended)

**Option A: Safe Path (Start Small)**

1. **Day 1 Morning** (2 hours)
   - Phase 3A: Backend block system
   - Validate all block types work

2. **Day 1 Afternoon** (1.5 hours)
   - Phase 3B: Create MarkdownBlock ONLY
   - Wire it into BlockRenderer
   - Test end-to-end with markdown query

3. **Day 1/2** (4-5 hours)
   - Phase 3B: Create remaining 13 components
   - Each component ~20-30 min to implement
   - Test each independently

4. **Day 2 Afternoon** (2 hours)
   - Phase 3C: Streaming integration
   - Test progressive block delivery

5. **Day 3 Morning** (1-2 hours)
   - Phase 3D: Intelligence features
   - Test intelligent block selection

**Total**: ~11-12 hours across 2-3 days

**Option B: Aggressive Path (All At Once)**

1. Do all of Phase 3A (2 hours)
2. Do all of Phase 3B (3 hours)
3. Do all of Phase 3C (2 hours)
4. Do all of Phase 3D (1-2 hours)

**Total**: 9-11 hours (requires focus and minimal breaks)

**Recommendation**: Do Option A. More manageable, easier to debug.

---

## 🧪 Testing Strategy

### Unit Tests

```bash
# Backend
python -m pytest orchestrator/ui/test_intent_detector.py
python -m pytest orchestrator/ui/test_block_generator.py

# Frontend
npm run test -- src/blocks
```

### Integration Tests

#### Test Suite: Common Query Types

1. **Visual Query**
   - Input: "Show me images of Q1"
   - Expected: [ImageGalleryBlock, SourcesBlock]
   - Verify: Gallery renders with images

2. **Comparison Query**
   - Input: "Compare Python and JavaScript"
   - Expected: [ComparisonBlock, TableBlock, SourcesBlock]
   - Verify: Side-by-side layout renders

3. **Timeline Query**
   - Input: "How to install the package?"
   - Expected: [TimelineBlock, CodeBlock, MarkdownBlock, SourcesBlock]
   - Verify: Steps show in order, code is highlighted

4. **Analytics Query**
   - Input: "What was Q1 revenue?"
   - Expected: [ChartBlock, MarkdownBlock, TableBlock, SourcesBlock]
   - Verify: Chart is interactive, table is sortable

5. **Instruction Query**
   - Input: "Explain machine learning"
   - Expected: [MarkdownBlock, CodeBlock, QuoteBlock, SourcesBlock]
   - Verify: Rich formatting, code syntax, quotes highlighted

---

## 📊 File Structure Summary

### Python Files to Create/Modify

```
orchestrator/ui/
├── __init__.py
├── blocks.py              ← EXTEND (add 13 TypedDicts)
├── builder.py             ← REPLACE (add intent detection)
├── block_generator.py     ← NEW (LLM block generation)
├── intent_detector.py     ← NEW (pattern matching)
└── block_strategies.py    ← NEW (intent → blocks mapping)

orchestrator/
├── nodes.py               ← MODIFY (pass blocks through)
└── streaming/
    └── streaming_runner.py← MODIFY (stream blocks)

api/
├── app.py                 ← MODIFY (/chat/stream)
└── schemas.py             ← EXTEND (ChatResponse.blocks)

orchestrator/state.py      ← EXTEND (add blocks field)
```

### TypeScript Files to Create/Modify

```
frontend/ui/src/
├── types/
│   └── blocks.ts          ← EXTEND (add 13 types)
├── blocks/
│   ├── BlockRenderer.tsx  ← EXTEND (add 13 cases)
│   ├── MarkdownBlock.tsx  ← NEW
│   ├── ImageBlock.tsx     ← NEW
│   ├── ImageGalleryBlock.tsx ← NEW
│   ├── TableBlock.tsx     ← NEW
│   ├── ChartBlock.tsx     ← NEW
│   ├── CodeBlock.tsx      ← NEW
│   ├── CardBlock.tsx      ← NEW
│   ├── TimelineBlock.tsx  ← NEW
│   ├── ComparisonBlock.tsx← NEW
│   ├── QuoteBlock.tsx     ← NEW
│   ├── PlaylistBlock.tsx  ← NEW
│   ├── AlertBlock.tsx     ← NEW
│   ├── DividerBlock.tsx   ← NEW
│   └── SourcesDetailedBlock.tsx ← NEW
├── hooks/
│   └── useChatStream.ts   ← MODIFY (block handling)
└── reducers/
    └── blockReducer.ts    ← MODIFY (ADD_BLOCK action)

package.json               ← ADD dependencies
```

---

## 🚨 Common Pitfalls to Avoid

1. **Don't change orchestrator core** - Phase 3 is additive
2. **Don't skip testing each component** - Bugs compound
3. **Don't inline ALL styling** - Use Tailwind classes
4. **Don't forget TypeScript types** - Catch errors early
5. **Don't make first component perfect** - Iterate quickly
6. **Don't test without streaming** - Can't see progressive rendering
7. **Don't hardcode block types** - Use switch statement for extensibility

---

## ✅ Success Criteria

When Phase 3 is complete, verify:

- [ ] All 15 block types render without errors
- [ ] Query "compare X and Y" shows ComparisonBlock
- [ ] Query "how to" shows TimelineBlock
- [ ] Query "chart/revenue" shows ChartBlock
- [ ] Blocks stream progressively (watch network tab)
- [ ] First block appears < 500ms after query
- [ ] All remaining blocks appear within 2 seconds
- [ ] Tables are sortable
- [ ] Images have zoom
- [ ] Code is syntax-highlighted
- [ ] All existing Phase 1-2 functionality still works
- [ ] UI looks noticeably better than ChatGPT
- [ ] No console errors or warnings
- [ ] Responsive design works on mobile/tablet/desktop

---

## 🎓 Learning Resources

If you need help with specific technologies:

- **React Markdown**: https://github.com/remarkjs/react-markdown
- **Recharts**: https://recharts.org/
- **Prismjs**: https://prismjs.com/
- **TypeScript Union Types**: https://www.typescriptlang.org/docs/handbook/unions-and-intersections.html
- **Python TypedDict**: https://docs.python.org/3/library/typing.html#typing.TypedDict
- **Server-Sent Events**: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events

---

## 🎬 Next Immediate Action

**Choose one**:

### To Start Small (Recommended)
```bash
cd backend
# Create orchestrator/ui/intent_detector.py first
# 30 min implementation + testing
```

### To Start Full
```bash
# Read PHASE_3_GENERATIVE_UI_PLAN.md Section: Phase 3A
# Follow file-by-file instructions
# ~2 hours to complete
```

Either way, start with Phase 3A. It's prerequisite for everything else.

---

## 📞 Debugging Tips

### Backend Issues
- Check orchestrator/state.py for blocks field
- Verify intent detection returns correct types
- Check block_generator output with: `print(json.dumps(block, indent=2))`

### Frontend Issues
- Check browser console for React errors
- Verify BlockRenderer switch cases cover all types
- Test each component independently before integration

### Streaming Issues
- Monitor network tab for SSE messages
- Check blockReducer dispatches events
- Verify frontend reduces blocks correctly

---

## 🏆 When Phase 3 is Complete

You'll have:

✅ **Better than ChatGPT**: Context-aware blocks, progressive rendering  
✅ **Production-ready**: Full test coverage, error handling  
✅ **Extensible**: Easy to add new block types  
✅ **Performant**: Progressive rendering feels fast  
✅ **Beautiful**: Professional visual hierarchy  

Your users will immediately notice the upgrade. 🚀

---

## 📋 Quick Reference: Phase 3 Summary

| Phase | Duration | Tasks | Files |
|-------|----------|-------|-------|
| **3A** | 2h | Intent detection, block types, generation | 5 Python files |
| **3B** | 3h | React components, styling | 14 React components |
| **3C** | 2h | Streaming, SSE, progressive rendering | 4 files (frontend+backend) |
| **3D** | 1-2h | Intelligence, smart block selection | 2 Python files |
| **Test** | 1-2h | Validation, debugging, polish | Various |

**Total: 9-11 hours**

---

## 🎯 Final Checklist Before Starting

- [ ] Read PHASE_3_SUMMARY.md (understand the vision)
- [ ] Read PHASE_3_BRAINSTORMING.md (understand architecture)
- [ ] Have PHASE_3_GENERATIVE_UI_PLAN.md open (reference during coding)
- [ ] Phase 1-2 is deployed/tested and working
- [ ] Backend environment is set up (`cd backend`, venv active)
- [ ] Frontend environment is set up (`cd frontend/ui`, npm ready)
- [ ] Comfortable with TypeScript Union types
- [ ] Ready to create 14 React components
- [ ] This document bookmarked for quick reference

**When all checked**: You're ready to implement Phase 3! 🚀
