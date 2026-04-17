# Deep Analysis: Markdown Table Rendering Failure

**Date**: April 12, 2026  
**Issue**: Comparison tables rendering as plain text despite multiple fixes  
**Status**: Root cause identified - Architecture-level changes recommended

---

## Executive Summary

After comprehensive analysis of external sources (LangChain generative UI), codebase inspection, and network trace analysis, the root cause is **malformed markdown table syntax from LLM** combined with **architectural mismatch** between generative UI expectations and traditional markdown parsing.

**Immediate Problem**: LLM generates malformed markdown separator rows  
**Underlying Problem**: Over-reliance on ReactMarkdown to parse arbitrary LLM output  
**Recommended Solution**: Adopt structured component approach (LangChain pattern) or backend parsing

---

## Problem Analysis

### 1. What We Observed

**Network Response (SSE event data)**:
```json
"content": "...presented in the exact table format you requested and followed by key insights and recommendations. | Feature | Option 1 | Option 2 | Option 3 \n| |---------|----------|----------\n|----------| | Feature description | ..."
```

**Console Logs**:
- ✅ `hasNewlines: true` - Newlines ARE present
- ✅ `contentLength: 6771` - Content transmitted correctly
- ✅ `hasPipes: true` - Pipe characters detected

**HTML Output**:
```html
<p class="mb-3 text-gray-800 font-normal leading-7 text-base">
  You wrote "summerization" — I'll assume you meant summarization. Below is a focused comparison analysis between summarization and translation, plus a third column for the combined task (translate + summarize), presented in the exact table format you requested and followed by key insights and recommendations. | Feature | Option 1 | Option 2 | Option 3 | |---------|----------|----------|----------| | Feature description | ...
</p>
```

**Result**: Entire content wrapped in single `<p>` tag instead of `<table>`

### 2. Root Cause Identified

#### Issue #1: Malformed Markdown Table Syntax

Looking at the network response closely:

```
| Feature | Option 1 | Option 2 | Option 3 \n
| |---------|----------|----------\n
|----------|
```

**The separator row is MALFORMED**:
- Expected: `|---------|----------|----------|----------|`
- Actual: `| |---------|----------|----------|----------|` (extra pipe and cell at start)

This causes ReactMarkdown's `remark-gfm` plugin to **fail to recognize it as a valid table**, falling back to treating pipes as literal text in a paragraph.

#### Issue #2: Text Before Table on Same Line

```
...presented in the exact table format you requested. | Feature | Option 1 |
```

Markdown tables **MUST** start on a new line. When narrative text appears before the first `|` on the same line, parsers cannot detect table boundaries.

#### Issue #3: Architectural Mismatch

**Current Architecture**:
```
LLM → Generate markdown string → Send to frontend → ReactMarkdown parses → Hope it renders correctly
```

**Problem**: We're depending on:
1. LLM to generate perfect markdown syntax (unreliable)
2. ReactMarkdown to parse whatever LLM outputs (fails on malformed syntax)
3. No validation or correction layer

**Modern Generative UI Architecture** (from LangChain docs):
```
LLM → Structured data extraction → Send typed data to specific component → Component renders
```

**Advantage**:
1. Backend controls which UI component to use
2. Data sent as JSON (headers, rows) not markdown strings
3. Frontend component handles rendering reliably
4. No dependency on LLM markdown syntax accuracy

---

## External Research: LangChain Generative UI

### Key Insights from Documentation

**Architecture Pattern**:
```python
# Backend: Push specific UI component with structured data
push_ui_message("weather", {"city": "London"}, message=message)
push_ui_message("table", {"headers": [...], "rows": [...]}, message=message)
```

```tsx
// Frontend: LoadExternalComponent or direct mapping
<LoadExternalComponent stream={thread} message={ui} />
```

**Advantages**:
1. **Type Safety**: Backend sends `{headers: string[], rows: string[][]}` not markdown string
2. **Component Mapping**: Backend decides "this is a table" → sends to TableComponent directly
3. **No Parsing Failures**: No dependency on markdown syntax correctness
4. **Streaming Updates**: Can update components incrementally (`merge: true`)
5. **Interactive Components**: Components can call backend actions (retry, filter, etc.)

**Our Gap**:
- We have 15+ block types defined (TableBlock, ComparisonBlock, etc.)
- But we're sending everything as `{type: "markdown", content: "..."}`
- Our `_generate_table_block()` function exists but rarely triggers due to intent detection issues

---

## Comparative Analysis: Current vs Recommended Architecture

### Current Implementation

**Backend** (`builder.py`):
```python
# Sends markdown string
blocks.append(generator.markdown_block(answer))
```

**Frontend** (`BlockRenderer.tsx`):
```tsx
case "markdown":
  return <MarkdownBlock content={block.content} />  // ReactMarkdown parses
```

**When it fails**:
- LLM generates: `text before table | col1 | col2 \n| |---|---\n|---| row1`
- ReactMarkdown can't parse malformed syntax
- Renders as `<p>` with literal pipes

### Recommended Architecture (3 Options)

#### Option 1: Backend Markdown Parsing (Quick Fix - 2-4 hours)

**Backend**:
```python
def build_ui_blocks(state):
    if detected_intent == "comparison":
        # Parse markdown table on backend
        table_data = parse_markdown_table(answer)
        if table_data:
            return generator.table_block(table_data["headers"], table_data["rows"])
        else:
            # Fallback to markdown
            return generator.markdown_block(answer)
```

**Advantages**:
- ✅ Minimal changes to frontend
- ✅ Backend controls parsing and validation
- ✅ Can fix malformed tables before sending
- ✅ Already have `TableBlock` component ready

**Disadvantages**:
- ⚠️ Still parsing markdown (just moved to backend)
- ⚠️ Doesn't solve LLM syntax issues long-term

#### Option 2: LLM Structured Output (Recommended - 4-8 hours)

**Backend** (using LLM structured output):
```python
from pydantic import BaseModel

class ComparisonTable(BaseModel):
    headers: List[str]
    rows: List[List[str]]
    insights: str

# Force LLM to output JSON
table = llm.with_structured_output(ComparisonTable).invoke(prompt)

# Send structured data
return generator.table_block(table.headers, table.rows)
```

**Advantages**:
- ✅ No markdown parsing needed
- ✅ LLM forced to return valid structure
- ✅ Type-safe end-to-end
- ✅ Validation happens at LLM level
- ✅ Future-proof for complex UI components

**Disadvantages**:
- ⚠️ Requires LLM with structured output support (we use Ollama - check compatibility)
- ⚠️ More backend changes

#### Option 3: Hybrid Approach (Best Long-term - 6-12 hours)

**Backend** (dual-mode):
```python
if detected_intent == "comparison":
    # Try structured output first
    try:
        table = llm.with_structured_output(ComparisonTable).invoke(prompt)
        return generator.table_block(table.headers, table.rows)
    except:
        # Fallback: parse markdown
        table_data = parse_markdown_table(answer)
        if table_data:
            return generator.table_block(table_data["headers"], table_data["rows"])
        else:
            return generator.markdown_block(answer)
```

**Advantages**:
- ✅ Best of both approaches
- ✅ Structured output when LLM supports it
- ✅ Fallback parsing for edge cases
- ✅ Gradual migration path

**Disadvantages**:
- ⚠️ More complex implementation
- ⚠️ Maintenance overhead of two paths

---

## Technical Deep Dive: Why ReactMarkdown Fails

### remark-gfm v4.0.1 Table Parsing Rules

**Valid markdown table**:
```markdown
| Header 1 | Header 2 | Header 3 |
|----------|----------|----------|
| Cell 1   | Cell 2   | Cell 3   |
```

**Requirements** (from GFM spec):
1. **Separator row**: Must contain only pipes (`|`), dashes (`-`), spaces, and colons (`:`)
2. **Column alignment**: Each separator must have at least one dash: `-` or `:-:` or `:--` or `--:`
3. **Column count**: Header, separator, and data rows must have same pipe count
4. **Line isolation**: Table cannot have text before first `|` on same line

### What Our LLM Generates (Malformed)

```markdown
...text here. | Feature | Option 1 | Option 2 | Option 3 
| |---------|----------|----------|----------|
```

**Violations**:
1. ❌ Text before table on same line
2. ❌ Separator row starts with `| |` (empty cell before separator)
3. ❌ Inconsistent column counts between rows

**Result**: remark-gfm rejects it as a table → treats as plain paragraph

### Why Our Backend Fixes Didn't Work

**Fix #1**: `_ensure_markdown_newlines()` - Added newlines between rows
- ✅ Fixed newline presence
- ❌ Didn't fix malformed separator row
- ❌ Didn't detect text-before-table on same line properly

**Fix #2**: Added newline before first pipe if text detected
- ✅ Should have worked for text-before-table
- ❌ But separator row still malformed: `| |---|---|`
- ❌ Single malformation is enough to fail parsing

### Debugging Evidence

**Console**: `hasNewlines: true` ✅  
**Network**: `\n` characters present ✅  
**HTML**: Still renders as `<p>` ❌

**Conclusion**: The problem is NOT missing newlines - it's **invalid table syntax** that ReactMarkdown correctly rejects.

---

## Recommended Solution (Detailed Implementation Plan)

### Solution: Backend Markdown Table Parser → TableBlock

**Priority**: High  
**Effort**: 2-4 hours  
**Impact**: Immediate fix + foundation for future improvements

### Implementation Steps

#### Step 1: Create Markdown Table Parser (backend)

**File**: `backend/orchestrator/ui/table_parser.py`

```python
import re
from typing import Optional, Dict, List
from loguru import logger

def parse_markdown_table(text: str) -> Optional[Dict[str, any]]:
    """
    Parse markdown table from text into structured data.
    Handles malformed tables by cleaning and extracting data.
    
    Returns:
        {
            "headers": ["Col1", "Col2", ...],
            "rows": [["cell1", "cell2", ...], ...],
            "has_separator": True/False
        }
    Or None if no table found.
    """
    lines = text.strip().split('\n')
    
    # Find lines with pipe characters
    table_lines = [line for line in lines if '|' in line]
    
    if len(table_lines) < 2:  # Need at least header + 1 row
        return None
    
    def parse_row(line: str) -> List[str]:
        """Extract cells from a table row, handling edge cases."""
        # Remove leading/trailing whitespace
        line = line.strip()
        
        # Split by pipe and clean
        cells = line.split('|')
        
        # Remove empty cells at start/end (from leading/trailing |)
        cells = [cell.strip() for cell in cells if cell.strip()]
        
        return cells
    
    def is_separator_row(cells: List[str]) -> bool:
        """Check if row is a separator (contains only dashes, pipes, colons, spaces)."""
        if not cells:
            return False
        
        for cell in cells:
            # Separator cells contain only: -, :, and spaces
            if not re.match(r'^[\s\-:]+$', cell):
                return False
        return True
    
    # Parse all rows
    parsed_rows = []
    separator_index = None
    
    for i, line in enumerate(table_lines):
        cells = parse_row(line)
        
        if is_separator_row(cells):
            separator_index = i
            continue  # Skip separator row
        
        if cells:  # Only add non-empty rows
            parsed_rows.append(cells)
    
    if not parsed_rows:
        return None
    
    # First non-separator row is the header
    headers = parsed_rows[0]
    rows = parsed_rows[1:]
    
    # Normalize row lengths (pad with empty strings if needed)
    max_cols = len(headers)
    normalized_rows = []
    
    for row in rows:
        if len(row) < max_cols:
            # Pad short rows
            row = row + [''] * (max_cols - len(row))
        elif len(row) > max_cols:
            # Truncate long rows
            row = row[:max_cols]
        normalized_rows.append(row)
    
    logger.info(f"✓ Parsed markdown table: {len(headers)} columns, {len(normalized_rows)} rows")
    
    return {
        "headers": headers,
        "rows": normalized_rows,
        "has_separator": separator_index is not None
    }
```

#### Step 2: Update builder.py to Use Parser

**File**: `backend/orchestrator/ui/builder.py`

```python
from orchestrator.ui.table_parser import parse_markdown_table

def build_ui_blocks(state: OrchestratorState) -> list[UIBlock]:
    # ... existing code ...
    
    # COMPARISON INTENT - Use table parser
    if detected_intent == "comparison" or "table" in block_strategy:
        logger.debug("🔄 Attempting to parse markdown table from answer")
        
        # Try to parse as table
        table_data = parse_markdown_table(answer)
        
        if table_data:
            logger.info(f"✅ Parsed table: {len(table_data['headers'])} columns, {len(table_data['rows'])} rows")
            blocks.append(generator.table_block(
                headers=table_data["headers"],
                rows=table_data["rows"],
                sortable=True,
                filterable=True
            ))
        else:
            logger.warning("⚠️ Table parsing failed, falling back to markdown")
            # Fallback: use markdown with newline fixes
            markdown_content = _ensure_markdown_newlines(answer)
            blocks.append(generator.markdown_block(markdown_content))
    
    # ... rest of existing code ...
```

#### Step 3: Remove Complex _ensure_markdown_newlines (No Longer Needed)

Since we're parsing tables directly, the newline reconstruction logic becomes unnecessary for table content. Keep it as a fallback for other markdown content.

#### Step 4: Update Aggregator Prompt (Optional Enhancement)

**File**: `backend/orchestrator/nodes.py`

```python
# In aggregator_node for comparison queries
if detected_intent == "comparison":
    aggregator_prompt = f"""You are an expert at creating comparison analyses.

User Query: {state["query"]}

Information gathered:
{steps_text}

Create a comparison table in markdown format.

CRITICAL TABLE FORMATTING RULES:
1. Put the table on its own lines (no text before or after)
2. First line: Header row with | Column1 | Column2 | Column3 |
3. Second line: Separator row with |---------|---------|---------|
4. Following lines: Data rows with | Cell1 | Cell2 | Cell3 |
5. Make sure each row has the SAME number of pipes
6. After the table, add insights as regular markdown text

Example format:
| Feature | Option 1 | Option 2 |
|---------|----------|----------|
| Speed   | Fast     | Slow     |
| Cost    | High     | Low      |

Key insights:
- Insight 1
- Insight 2

Your comparison analysis:"""
```

### Testing Plan

1. **Test valid markdown table**: Ensure parser extracts correctly
2. **Test malformed table**: Ensure parser handles gracefully
3. **Test comparison query**: Ask "compare X and Y" and verify TableBlock renders
4. **Test fallback**: If parsing fails, ensure markdown fallback works
5. **Test sorting/filtering**: Verify TableBlock interactive features work

### Success Criteria

- ✅ Comparison queries render as actual `<table>` HTML elements
- ✅ Table has sortable columns and search filter
- ✅ No more plain text rendering of pipe characters
- ✅ Graceful fallback to markdown if parsing fails
- ✅ Backend logs show "Parsed table: X columns, Y rows"

---

## Alternative Solutions Considered

### 1. Fix Markdown Syntax with Regex

**Approach**: Use regex to fix malformed separator rows before sending to frontend

**Pros**: Quick fix  
**Cons**: Fragile, doesn't handle all edge cases, still depends on markdown parsing

**Verdict**: ❌ Too fragile, not recommended

### 2. Use Different Markdown Library

**Approach**: Replace react-markdown with `marked` or `markdown-it`

**Pros**: Different parser might handle edge cases differently  
**Cons**: Unlikely to fix malformed syntax, just different failure modes

**Verdict**: ❌ Doesn't address root cause

### 3. Custom Table Regex Extractor on Frontend

**Approach**: Extract tables from markdown string in MarkdownBlock before passing to ReactMarkdown

**Pros**: Frontend-only change  
**Cons**: Duplicates parsing logic, harder to maintain, doesn't solve LLM syntax issues

**Verdict**: ⚠️ Possible but backend parsing is cleaner

### 4. Force LLM to Use JSON Output

**Approach**: Use LLM with structured output to return JSON table data

**Pros**: Cleanest solution, no parsing needed, type-safe  
**Cons**: Requires LLM with structured output support (check Ollama compatibility)

**Verdict**: ✅ Best long-term solution, requires LLM capability verification

---

## Implementation Recommendation

### Immediate (Today): Backend Table Parser

**Effort**: 2-4 hours  
**Risk**: Low  
**Impact**: High - Fixes comparison rendering immediately

**Action Items**:
1. ✅ Create `table_parser.py` with robust markdown table parsing
2. ✅ Update `builder.py` to use parser for comparison intent
3. ✅ Test with current comparison queries
4. ✅ Verify TableBlock renders correctly with interactive features

### Short-term (Next Week): Enhanced LLM Prompts

**Effort**: 1-2 hours  
**Risk**: Low  
**Impact**: Medium - Reduces malformed table frequency

**Action Items**:
1. Update aggregator prompts with explicit table formatting rules
2. Add examples of correct table syntax
3. Monitor LLM output quality

### Long-term (Next Sprint): LLM Structured Output

**Effort**: 4-8 hours  
**Risk**: Medium (depends on LLM capabilities)  
**Impact**: Very High - Eliminates parsing issues entirely

**Action Items**:
1. Research Ollama structured output support
2. Implement Pydantic models for table data
3. Migrate comparison queries to structured output
4. Add fallback to markdown parsing for edge cases

---

## Conclusion

**Root Cause**: Malformed markdown table syntax from LLM that ReactMarkdown correctly rejects

**Why Previous Fixes Failed**: We fixed newlines but not the separator row malformation

**Recommended Solution**: Backend markdown table parser → send as TableBlock with structured data

**Why This Works**:
- ✅ No dependency on LLM markdown syntax accuracy
- ✅ Robust parsing with error handling
- ✅ Leverages existing TableBlock component
- ✅ Foundation for future structured output migration
- ✅ Immediate fix with minimal risk

**Next Steps**: Implement backend table parser as described in Implementation Steps above.

---

## Appendix: Code Examples

### Example Malformed Table (From Network Trace)

```markdown
...text before. | Feature | Option 1 | Option 2 | Option 3 
| |---------|----------|----------|----------|
| Feature description | Summarization | Translation | Combined |
```

**Problems**:
1. Text on same line as header
2. Separator row starts with `| |` (extra pipe)
3. Inconsistent formatting

### Example Parsed Output

**Input**: Malformed table string  
**Parser Output**:
```python
{
    "headers": ["Feature", "Option 1", "Option 2", "Option 3"],
    "rows": [
        ["Feature description", "Summarization", "Translation", "Combined"],
        ["Primary objective", "Condense content", "Preserve semantic content", "Achieve both"],
        # ... more rows
    ],
    "has_separator": True
}
```

**Frontend Rendering**: Proper `<table>` with sorting and filtering

---

**Document Version**: 1.0  
**Last Updated**: April 12, 2026  
**Author**: Deep Analysis - Intelligent Doc QA Project
