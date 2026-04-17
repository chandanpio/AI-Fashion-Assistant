"""
Content Parsers for Generative UI

Robust parsers that extract structured data from text for each block type.
Follows LangChain generative UI patterns - convert text to structured data.

Performance-optimized with early exits and minimal regex.
"""

import re
from typing import Optional, Dict, List, Any, Tuple
from loguru import logger
from collections import Counter


# ============ TABLE PARSER ============

def _reconstruct_table_newlines(text: str) -> str:
    """
    Reconstruct newlines in a single-line markdown table.
    
    Handles cases like:
    "| col1 | col2 | |---|---| | data1 | data2 |"
    
    Converts to:
    "| col1 | col2 |\n|---|---|\n| data1 | data2 |"
    
    Args:
        text: Single-line table string
        
    Returns:
        Table with newlines inserted at row boundaries
    """
    # Remove text before first pipe if it exists
    if '|' in text:
        first_pipe_idx = text.index('|')
        text_before = text[:first_pipe_idx].strip()
        if len(text_before) > 20:
            # Remove narrative text
            text = text[first_pipe_idx:]
    
    # Strategy: Extract header row first to determine column count
    # Header row is the first sequence of pipes (no dashes or few dashes)
    
    # Find all pipe positions
    pipe_positions = [i for i, char in enumerate(text) if char == '|']
    
    if len(pipe_positions) < 4:
        return text  # Not enough pipes for a table
    
    # Determine column count from first row (header)
    # Usually: | col1 | col2 | col3 | = 4 pipes = 3 columns
    column_count = None
    
    # Look for the transition from non-dash to dash content
    dash_start_idx = None
    
    for i in range(len(pipe_positions) - 1):
        start = pipe_positions[i]
        end = pipe_positions[i + 1]
        segment = text[start:end]
        
        # Check if this segment is mostly dashes (separator marker)
        dash_ratio = segment.count('-') / max(1, len(segment.strip()))
        
        if dash_ratio > 0.3:  # More than 30% dashes = likely separator start
            dash_start_idx = i
            column_count = i  # The number of segments/pipes before separator = columns
            break
    
    if column_count is None:
        # No clear separator found, estimate from total pipes
        # Assume reasonable 3-5 column table
        total_pipes = len(pipe_positions)
        if total_pipes <= 8:
            column_count = 3
        elif total_pipes <= 12:
            column_count = 4
        else:
            column_count = 5
    
    logger.debug(f"  Detected table with {column_count} columns")
    
    # Insert newlines after every column_count pipes
    result = []
    pipe_count = 0
    
    for i, char in enumerate(text):
        result.append(char)
        
        if char == '|':
            pipe_count += 1
            
            # After completing a row, add newline
            if column_count > 0 and pipe_count % column_count == 0 and pipe_count > 0:
                # Check if there's more content after this
                remaining_text = text[i+1:].strip()
                if remaining_text:
                    result.append('\n')
    
    reconstructed = ''.join(result)
    logger.debug(f"  Reconstructed table with newlines")
    return reconstructed


def parse_markdown_table(text: str) -> Optional[Dict[str, Any]]:
    """
    Parse markdown table into structured data.
    Handles malformed tables robustly, INCLUDING tables without newlines.
    
    Args:
        text: Text potentially containing markdown table
        
    Returns:
        {
            "headers": ["Col1", "Col2", ...],
            "rows": [["cell1", "cell2", ...], ...],
            "metadata": {"has_separator": bool, "column_count": int}
        }
        Or None if no valid table found.
    """
    if '|' not in text:
        return None  # Early exit - no pipes means no table
    
    # CRITICAL FIX: Extract table portion before insights/footer content
    # Look for markers that indicate end of table: "Key Insights", "##", "**Key", etc.
    insight_markers = [
        "**Key Insights",
        "Key Insights:",
        "Key Insights -",  # ADDED: Match common format
        "###",
        "##",
        "\n\n- Choose",  # Common insight pattern
        "Rotations",  # Food example text
    ]
    
    extracted_text = text
    for marker in insight_markers:
        if marker in text:
            # Extract only the portion before this marker
            idx = text.index(marker)
            extracted_text = text[:idx]
            logger.debug(f"  Found insights marker '{marker}', extracted table portion only")
            break
    
    # CRITICAL FIX: Handle single-line tables (embedded in narrative)
    # If there's only ONE line with many pipes, that's a single-line embedded table
    temp_lines = extracted_text.split('\n')
    temp_tables_lines = [line for line in temp_lines if '|' in line]
    
    if len(temp_tables_lines) == 1 and extracted_text.count('|') >= 8:
        # Single line with pipes - likely single-line embedded table
        logger.debug(f"  Detected single-line embedded table: 1 line with {extracted_text.count('|')} pipes")
        # Use just the table line for further processing
        extracted_text = temp_tables_lines[0]
    elif extracted_text.count('|') >= 8 and extracted_text.count('\n') <= 2:
        # Could be a single-line embedded table with minimal newlines
        logger.debug(f"  Detected possible embedded table ({extracted_text.count('|')} pipes, {extracted_text.count(chr(10))} newlines)")
        
        # Try to extract the table portion directly
        # Look for pipe clustering
        pipe_positions = [i for i, c in enumerate(extracted_text) if c == '|']
        
        if len(pipe_positions) >= 6:
            # Find the densest pipe region (most pipes within a window)
            window_size = 300
            max_pipes_in_window = 0
            best_window_start = 0
            
            for i in range(0, len(extracted_text) - window_size + 1, 50):
                window = extracted_text[i:i+window_size]
                pipes_in_window = window.count('|')
                
                if pipes_in_window > max_pipes_in_window:
                    max_pipes_in_window = pipes_in_window
                    best_window_start = i
            
            if max_pipes_in_window >= 6:
                # Found a high-pipe region, extract table from that region
                # Expand window to include complete table structure
                start = best_window_start
                end = best_window_start + window_size
                
                # Contract to actual table content (look for narrative text before/after)
                # Move forward to first pipe
                while start < len(extracted_text) and extracted_text[start] != '|':
                    start += 1
                
                # Find end by looking for when pipe density drops
                temp_end = start + 100
                while temp_end < len(extracted_text):

                    chunk = extracted_text[temp_end:min(temp_end + 100, len(extracted_text))]
                    if chunk.count('|') < 3:  # Pipes become sparse
                        # Found end of table region
                        # Back up to last pipe
                        while temp_end > start and extracted_text[temp_end] != '|':
                            temp_end -= 1
                        end = temp_end + 1
                        break
                    temp_end += 100
                
                table_region = extracted_text[start:end].strip()
                logger.debug(f"  Extracted embedded table region: {len(table_region)} chars, {table_region.count('|')} pipes")
                
                # Try to parse this extracted region
                # First check if it needs newline reconstruction
                if table_region.count('|') >= 8 and table_region.count('\n') == 0:
                    logger.debug(f"  Reconstructing newlines in embedded table...")
                    table_region = _reconstruct_table_newlines(table_region)
                
                extracted_text = table_region  # Use the extracted region for parsing
    
    # Legacy path: if we have a reconstructed/extracted/original text
    pipes_count = extracted_text.count('|')
    newline_count = extracted_text.count('\n')
    logger.debug(f"  Text analysis: {pipes_count} pipes, {newline_count} newlines")
    
    if '\n' not in extracted_text and extracted_text.count('|') >= 8:
        logger.debug("  Detecting single-line table, reconstructing rows...")
        extracted_text = _reconstruct_table_newlines(extracted_text)
        logger.debug(f"  After reconstruction: {extracted_text.count(chr(10))} newlines")
    
    lines = extracted_text.strip().split('\n')
    logger.debug(f"  Lines after split: {len(lines)}, table_lines with pipes:")
    
    # Find lines with pipe characters
    table_lines = [line for line in lines if '|' in line]
    
    for i, tl in enumerate(table_lines[:3]):
        logger.debug(f"    Line {i}: {tl[:50]}...")
    
    if len(table_lines) < 2:  # Need at least header + 1 row
        logger.debug(f"  Not enough table lines: {len(table_lines)} (need >= 2)")
        return None
    
    def parse_row(line: str) -> List[str]:
        """Extract cells from a table row."""
        line = line.strip()
        
        # CRITICAL: Remove text before first pipe (narrative text)
        if '|' in line:
            first_pipe_idx = line.index('|')
            # Check if there's substantial text before first pipe (>20 chars)
            # This is likely narrative text, not a table cell
            text_before = line[:first_pipe_idx].strip()
            if len(text_before) > 20 and not text_before.startswith(('|', '-')):
                # Remove the narrative text
                line = line[first_pipe_idx:]
        
        cells = line.split('|')
        # Remove empty cells from leading/trailing pipes
        cells = [cell.strip() for cell in cells if cell.strip()]
        return cells
    
    def is_separator_row(cells: List[str]) -> bool:
        """Check if row is a separator (only dashes, colons, spaces)."""
        if not cells:
            return False
        for cell in cells:
            if not re.match(r'^[\s\-:]+$', cell):
                return False
        return True
    
    # Parse all rows
    parsed_rows = []
    separator_found = False
    skipped_misaligned = 0
    
    for line in table_lines:
        cells = parse_row(line)
        
        if is_separator_row(cells):
            separator_found = True
            continue  # Skip separator row
        
        if cells:
            parsed_rows.append(cells)
    
    if not parsed_rows:
        logger.debug(f"  No valid rows parsed from table")
        return None
    
    # First non-separator row is header
    headers = parsed_rows[0]

    rows = parsed_rows[1:] if len(parsed_rows) > 1 else []
    
    # CRITICAL FIX: Filter out rows with wrong column count if majority align
    # This handles cases where some rows got corrupt/misaligned
    if rows:
        expected_cols = len(headers)
        col_counts = [len(row) for row in rows]
        
        # Count which column count is most common
        count_freq = Counter(col_counts)
        most_common_cols = count_freq.most_common(1)[0][0]
        
        # If most rows have consistent column count, filter out misaligned ones
        if most_common_cols != expected_cols and count_freq[most_common_cols] > len(rows) * 0.5:
            logger.debug(f"  Detected misaligned rows: {expected_cols} headers but {most_common_cols} is most common")
            logger.debug(f"  Headers: {headers}")
            logger.debug(f"  Row column counts: {col_counts}")
            
            # Keep only rows matching most common column count
            rows = [row for row in rows if len(row) == most_common_cols]
            
            # If we filtered out rows but still have some, adjust headers if needed
            if rows and most_common_cols != len(headers):
                # Keep original headers even if counts don't match - will normalize
                logger.debug(f"  Normalized to {len(rows)} valid rows")
    
    # Normalize row lengths (pad short rows, truncate long ones)
    max_cols = len(headers)
    normalized_rows = []
    
    for row in rows:
        if len(row) < max_cols:
            row = row + [''] * (max_cols - len(row))
        elif len(row) > max_cols:
            row = row[:max_cols]
        normalized_rows.append(row)
    
    logger.debug(f"✓ Parsed table: {len(headers)} cols, {len(normalized_rows)} rows")
    
    return {
        "headers": headers,
        "rows": normalized_rows,
        "metadata": {
            "has_separator": separator_found,
            "column_count": len(headers),
            "row_count": len(normalized_rows)
        }
    }


# ============ CODE BLOCK PARSER ============

def parse_code_blocks(text: str) -> List[Dict[str, str]]:
    """
    Extract code blocks from markdown text.
    
    Args:
        text: Text potentially containing ```language code blocks
        
    Returns:
        List of {
            "language": "python/javascript/etc",
            "code": "...",
            "line_start": int,
            "line_end": int
        }
    """
    code_blocks = []
    
    # Pattern: ```language\ncode\n```
    pattern = r'```(\w+)?\n(.*?)```'
    matches = re.finditer(pattern, text, re.DOTALL)
    
    for match in matches:
        language = match.group(1) or "text"
        code = match.group(2).strip()
        
        if code:  # Only add non-empty code blocks
            code_blocks.append({
                "language": language,
                "code": code,
                "start_pos": match.start(),
                "end_pos": match.end()
            })
    
    logger.debug(f"✓ Found {len(code_blocks)} code blocks")
    return code_blocks


# ============ LIST PARSER ============

def parse_lists(text: str) -> Dict[str, Any]:
    """
    Parse bullet/numbered lists from text.
    
    Args:
        text: Text potentially containing lists
        
    Returns:
        {
            "unordered": [["item1", "item2", ...], ...],  # Grouped by sections
            "ordered": [[...], ...],
            "metadata": {"total_items": int, "has_nested": bool}
        }
    """
    lines = text.split('\n')
    
    unordered_lists = []
    ordered_lists = []
    current_unordered = []
    current_ordered = []
    
    for line in lines:
        stripped = line.strip()
        
        # Unordered list patterns: -, *, •
        if re.match(r'^[\-\*•]\s+', stripped):
            item = re.sub(r'^[\-\*•]\s+', '', stripped)
            current_unordered.append(item)
        # Ordered list pattern: 1., 2., etc.
        elif re.match(r'^\d+\.\s+', stripped):
            item = re.sub(r'^\d+\.\s+', '', stripped)
            current_ordered.append(item)
        else:
            # End of current list
            if current_unordered:
                unordered_lists.append(current_unordered)
                current_unordered = []
            if current_ordered:
                ordered_lists.append(current_ordered)
                current_ordered = []
    
    # Don't forget last list
    if current_unordered:
        unordered_lists.append(current_unordered)
    if current_ordered:
        ordered_lists.append(current_ordered)
    
    total_items = sum(len(lst) for lst in unordered_lists + ordered_lists)
    
    return {
        "unordered": unordered_lists,
        "ordered": ordered_lists,
        "metadata": {
            "total_items": total_items,
            "has_unordered": len(unordered_lists) > 0,
            "has_ordered": len(ordered_lists) > 0
        }
    }


# ============ COMPARISON PARSER ============

def parse_comparison(text: str) -> Optional[Dict[str, Any]]:
    """
    Parse comparison text into structured left/right format.
    Looks for "vs", "versus", side-by-side patterns.
    
    Args:
        text: Text potentially containing comparison
        
    Returns:
        {
            "left": {"title": str, "items": [str, ...]},
            "right": {"title": str, "items": [str, ...]},
            "conclusion": str  # Optional summary
        }
        Or None if not a clear comparison.
    """
    # Quick check for comparison indicators
    comparison_indicators = ['vs', 'versus', 'compared to', 'difference between']
    if not any(indicator in text.lower() for indicator in comparison_indicators):
        return None
    
    # Try to extract titles (e.g., "Option A vs Option B")
    title_match = re.search(r'([A-Za-z\s]+)\s+(?:vs\.?|versus)\s+([A-Za-z\s]+)', text, re.IGNORECASE)
    
    if title_match:
        left_title = title_match.group(1).strip()
        right_title = title_match.group(2).strip()
    else:
        left_title = "Option 1"
        right_title = "Option 2"
    
    # For now, return basic structure (can be enhanced with NLP)
    return {
        "left": {
            "title": left_title,
            "items": []  # Could extract specific points
        },
        "right": {
            "title": right_title,
            "items": []
        },
        "metadata": {
            "has_structure": False,  # Indicates if items were extracted
            "comparison_type": "general"
        }
    }


# ============ TIMELINE/PROCESS PARSER ============

def parse_timeline(text: str) -> Optional[List[Dict[str, str]]]:
    """
    Parse step-by-step process or timeline from text.
    
    Args:
        text: Text with numbered steps or timeline
        
    Returns:
        [{
            "title": "Step 1: ...",
            "description": "...",
            "status": "completed/pending/active"
        }, ...]
        Or None if no clear timeline.
    """
    lines = text.split('\n')
    steps = []
    
    # Pattern: "Step N:", "N.", "Phase N:", etc.
    step_pattern = r'^(?:Step|Phase)?\s*(\d+)[\.:]\s*(.*)'
    
    for line in lines:
        stripped = line.strip()
        match = re.match(step_pattern, stripped, re.IGNORECASE)
        
        if match:
            step_num = match.group(1)
            step_text = match.group(2)
            
            # Split title from description if there's a delimiter
            if '-' in step_text:
                parts = step_text.split('-', 1)
                title = f"Step {step_num}: {parts[0].strip()}"
                description = parts[1].strip() if len(parts) > 1 else ""
            else:
                title = f"Step {step_num}: {step_text}"
                description = ""
            
            steps.append({
                "title": title,
                "description": description,
                "status": "completed"  # Default - can be enhanced
            })
    
    if len(steps) >= 2:  # At least 2 steps to be a timeline
        logger.debug(f"✓ Parsed timeline: {len(steps)} steps")
        return steps
    
    return None


# ============ KEY INSIGHTS PARSER ============

def parse_key_insights(text: str) -> List[str]:
    """
    Extract key insights, takeaways, or highlights from text.
    Looks for sections with keywords like "key", "important", "summary".
    
    Args:
        text: Text potentially containing insights
        
    Returns:
        List of insight strings
    """
    insights = []
    lines = text.split('\n')
    
    in_insights_section = False
    insight_keywords = ['key insight', 'important', 'takeaway', 'summary', 'conclusion']
    
    for line in lines:
        lower_line = line.lower()
        
        # Detect start of insights section
        if any(keyword in lower_line for keyword in insight_keywords):
            in_insights_section = True
            continue
        
        # Extract bullet points in insights section
        if in_insights_section:
            stripped = line.strip()
            if re.match(r'^[\-\*•]\s+', stripped):
                insight = re.sub(r'^[\-\*•]\s+', '', stripped)
                if insight:
                    insights.append(insight)
            elif stripped and not stripped.startswith('#'):
                # Non-bullet line might end the section
                in_insights_section = False
    
    return insights


# ============ STRUCTURED DATA DETECTOR ============

def detect_content_structure(text: str) -> Dict[str, bool]:
    """
    Quick scan to detect what structured content exists in text.
    Used for early routing decisions.
    
    Args:
        text: Input text
        
    Returns:
        {
            "has_table": bool,
            "has_code": bool,
            "has_lists": bool,
            "has_comparison": bool,
            "has_timeline": bool,
            "has_images": bool,
            "complexity": "simple"|"moderate"|"complex"
        }
    """
    structure = {
        "has_table": '|' in text and text.count('|') >= 6,
        "has_code": '```' in text,
        "has_lists": bool(re.search(r'^\s*[\-\*•]\s+', text, re.MULTILINE)),
        "has_comparison": any(word in text.lower() for word in ['vs', 'versus', 'compare']),
        "has_timeline": bool(re.search(r'(?:Step|Phase)\s*\d+', text, re.IGNORECASE)),
        "has_images": bool(re.search(r'!\[.*?\]\(.*?\)', text)),
    }
    
    # Calculate complexity
    structure_count = sum(structure.values())
    if structure_count == 0:
        complexity = "simple"
    elif structure_count <= 2:
        complexity = "moderate"
    else:
        complexity = "complex"
    
    structure["complexity"] = complexity
    
    return structure


# ============ CHART DATA PARSER ============

def parse_chart_data(text: str) -> Optional[Dict[str, Any]]:
    """
    Extract numerical data suitable for charting.
    Looks for patterns like "X: 10, Y: 20" or tables with numbers.
    
    Args:
        text: Text potentially containing chartable data
        
    Returns:
        {
            "chart_type": "bar"|"line"|"pie",
            "data": [{"label": str, "value": float}, ...],
            "title": str
        }
        Or None if no chartable data found.
    """
    # Look for key-value pairs with numbers
    # Pattern: "Label: Number"
    pattern = r'([A-Za-z\s]+):\s*(\d+(?:\.\d+)?)'
    matches = re.findall(pattern, text)
    
    if len(matches) >= 2:  # At least 2 data points
        data = [
            {"label": label.strip(), "value": float(value)}
            for label, value in matches
        ]
        
        return {
            "chart_type": "bar",  # Default
            "data": data,
            "title": "Data Visualization",
            "metadata": {
                "auto_generated": True,
                "data_points": len(data)
            }
        }
    
    return None


# ============ UTILITY: CLEAN TEXT ============

def clean_for_display(text: str) -> str:
    """
    Clean text for display - remove excessive whitespace, normalize.
    
    Args:
        text: Raw text
        
    Returns:
        Cleaned text
    """
    # Remove excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Normalize whitespace
    text = re.sub(r'[ \t]+', ' ', text)
    
    # Strip leading/trailing space from each line
    lines = [line.rstrip() for line in text.split('\n')]
    text = '\n'.join(lines)
    
    return text.strip()


# ============ PERFORMANCE OPTIMIZATION ============

def quick_content_check(text: str) -> Tuple[bool, List[str]]:
    """
    Ultra-fast check for structured content presence.
    Used for early routing - avoids expensive parsing.
    
    Args:
        text: Input text
        
    Returns:
        (has_structured_content: bool, content_types: [str, ...])
    """
    content_types = []
    
    # Super fast character-based checks
    if '|' in text and text.count('|') >= 6:
        content_types.append("table")
    
    if '```' in text:
        content_types.append("code")
    
    if bool(re.search(r'^\s*[\-\*•]', text, re.MULTILINE)):
        content_types.append("list")
    
    if any(word in text.lower() for word in ['step 1', 'step 2', 'phase 1']):
        content_types.append("timeline")
    
    has_structured = len(content_types) > 0
    
    return has_structured, content_types
