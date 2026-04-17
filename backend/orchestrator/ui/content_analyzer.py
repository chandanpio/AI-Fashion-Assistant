"""
Content Analyzer for Generative UI

Intelligent analyzer that determines optimal block types for content.
Follows LangChain generative UI pattern: analyze content → select components → extract data.

Performance-optimized with quick checks before expensive operations.
"""

from typing import List, Dict, Any, Tuple
from loguru import logger
from orchestrator.ui.content_parsers import (
    parse_markdown_table,
    parse_code_blocks,
    parse_lists,
    parse_comparison,
    parse_timeline,
    parse_key_insights,
    parse_chart_data,
    detect_content_structure,
    quick_content_check,
)


class ContentAnalyzer:
    """
    Analyzes content and determines optimal block composition.
    Separates detection from rendering for performance.
    """
    
    def __init__(self):
        self.analysis_cache = {}
    
    def analyze(self, text: str, intent: str = "") -> Dict[str, Any]:
        """
        Comprehensive content analysis.
        
        Args:
            text: Content to analyze
            intent: Query intent hint (optional, helps optimization)
            
        Returns:
            {
                "blocks_needed": ["markdown", "table", "code", ...],
                "parsed_data": {
                    "table": {...},
                    "code_blocks": [...],
                    "lists": {...},
                    # etc.
                },
                "primary_block": "markdown"|"table"|"code",
                "complexity": "simple"|"moderate"|"complex",
                "recommendations": {
                    "use_markdown": bool,
                    "use_table": bool,
                    "use_code": bool,
                    # etc.
                }
            }
        """
        # Quick check first (fast path)
        has_structured, quick_types = quick_content_check(text)
        
        if not has_structured and len(text) < 500:
            # Simple text - use markdown only
            return {
                "blocks_needed": ["markdown"],
                "parsed_data": {},
                "primary_block": "markdown",
                "complexity": "simple",
                "recommendations": {"use_markdown": True}
            }
        
        # Full analysis for complex content
        structure = detect_content_structure(text)
        parsed_data = {}
        blocks_needed = []
        recommendations = {}
        
        # ===== TABLE ANALYSIS (PRIORITY FOR COMPARISON) =====
        # CRITICAL: For comparison queries, ALWAYS try table parsing first
        if structure["has_table"] or intent == "comparison":
            logger.debug("  Analyzing table content...")
            table_data = parse_markdown_table(text)
            if table_data and len(table_data["rows"]) > 0:
                parsed_data["table"] = table_data
                blocks_needed.append("table")
                recommendations["use_table"] = True
                logger.info(f"  ✓ Table detected: {len(table_data['headers'])} columns, {len(table_data['rows'])} rows")
            else:
                # Has pipes but not a valid table - keep as markdown
                recommendations["use_markdown"] = True
        
        # ===== CODE ANALYSIS =====
        if structure["has_code"]:
            logger.debug("  Analyzing code blocks...")
            code_blocks = parse_code_blocks(text)
            if code_blocks:
                parsed_data["code_blocks"] = code_blocks
                blocks_needed.append("code")
                recommendations["use_code"] = True
                logger.info(f"  ✓ Code blocks detected: {len(code_blocks)} blocks")
        
        # ===== LIST ANALYSIS =====
        if structure["has_lists"]:
            logger.debug("  Analyzing lists...")
            list_data = parse_lists(text)
            if list_data["metadata"]["total_items"] >= 3:
                parsed_data["lists"] = list_data
                # Lists are usually well-rendered in markdown
                recommendations["use_markdown"] = True
                logger.info(f"  ✓ Lists detected: {list_data['metadata']['total_items']} items")
        
        # ===== COMPARISON ANALYSIS =====
        if structure["has_comparison"] or intent == "comparison":
            logger.debug("  Analyzing comparison content...")
            comparison_data = parse_comparison(text)
            if comparison_data:
                parsed_data["comparison"] = comparison_data
                # Check if we already have a table for comparison
                if "table" not in blocks_needed:
                    blocks_needed.append("comparison")
                    recommendations["use_comparison"] = True
                logger.info(f"  ✓ Comparison structure detected")
        
        # ===== TIMELINE ANALYSIS =====
        if structure["has_timeline"] or intent == "process":
            logger.debug("  Analyzing timeline/process...")
            timeline_data = parse_timeline(text)
            if timeline_data:
                parsed_data["timeline"] = timeline_data
                blocks_needed.append("timeline")
                recommendations["use_timeline"] = True
                logger.info(f"  ✓ Timeline detected: {len(timeline_data)} steps")
        
        # ===== KEY INSIGHTS ANALYSIS =====
        insights = parse_key_insights(text)
        if insights:
            parsed_data["insights"] = insights
            # Could use quote blocks for insights
            if len(insights) <= 3:
                recommendations["use_quote"] = True
        
        # ===== CHART DATA ANALYSIS =====
        if intent in ["analytics", "data"]:
            chart_data = parse_chart_data(text)
            if chart_data:
                parsed_data["chart"] = chart_data
                blocks_needed.append("chart")
                recommendations["use_chart"] = True
                logger.info(f"  ✓ Chart data detected: {len(chart_data['data'])} points")
        
        # ===== PRIMARY BLOCK DETERMINATION =====
        # Determine which block should be the primary content carrier
        if "table" in blocks_needed:
            primary_block = "table"
        elif "code" in blocks_needed:
            primary_block = "code"
        elif "timeline" in blocks_needed:
            primary_block = "timeline"
        else:
            primary_block = "markdown"
            blocks_needed.append("markdown")  # Always add markdown as fallback
        
        # ===== ENSURE MARKDOWN IS INCLUDED =====
        # Markdown handles narrative text, explanations, etc.
        if "markdown" not in blocks_needed and len(text) > 200:
            blocks_needed.append("markdown")
            recommendations["use_markdown"] = True
        
        logger.info(f"  Analysis complete: {len(blocks_needed)} block types, primary={primary_block}")
        
        return {
            "blocks_needed": blocks_needed,
            "parsed_data": parsed_data,
            "primary_block": primary_block,
            "complexity": structure["complexity"],
            "recommendations": recommendations,
            "structure": structure,
        }
    
    def split_content_by_blocks(self, text: str, analysis: Dict[str, Any]) -> Dict[str, str]:
        """
        Split content into sections for different block types.
        Robustly removes code blocks and tables from markdown content.
        
        Handles:
        - Single-line tables (no newlines between rows)
        - Mixed content (narrative + pipes on same line)
        - Properly formatted multi-line tables
        
        Args:
            text: Original text
            analysis: Result from analyze()
            
        Returns:
            {
                "markdown_content": "...",  # Text without code/tables
                "table_content": "...",      # Just the table markdown
                "code_content": "...",       # Just code blocks
            }
        """
        sections = {
            "markdown_content": text,
            "table_content": "",
            "code_content": "",
        }
        
        # ===== REMOVE CODE BLOCKS =====
        if "code_blocks" in analysis["parsed_data"]:
            for code_block in analysis["parsed_data"]["code_blocks"]:
                # Remove the ```language\ncode\n``` block by position
                start = code_block.get("start_pos")
                end = code_block.get("end_pos")
                
                if start is not None and end is not None:
                    sections["markdown_content"] = (
                        sections["markdown_content"][:start] + 
                        "\n\n[Code block shown separately]\n\n" +
                        sections["markdown_content"][end:]
                    )
        
        # ===== REMOVE TABLE CONTENT (ROBUST) =====
        if "table" in analysis["parsed_data"]:
            table_data = analysis["parsed_data"]["table"]
            markdown_content = sections["markdown_content"]
            
            logger.info(f"🔍 Extracting table from markdown...")
            logger.info(f"   Original: {len(markdown_content)} chars, {markdown_content.count('|')} pipes")
            logger.info(f"   Newlines: {markdown_content.count(chr(10))}")
            logger.info(f"   Headers: {table_data['headers']}")
            logger.info(f"   Rows: {len(table_data['rows'])}")
            
            extracted = False
            
            # First check: is this single-line content?
            has_newlines = '\n' in markdown_content
            logger.info(f"   Single-line content: {not has_newlines}")
            
            # Check if most content is on one line with embedded table
            lines = markdown_content.split('\n')
            if len(lines) > 0:
                # If the first line has most of the pipes, treat content as "effectively single-line"
                first_line_pipes = lines[0].count('|')
                total_pipes = markdown_content.count('|')
                pipe_concentration = first_line_pipes / total_pipes if total_pipes > 0 else 0
                logger.info(f"   Pipe concentration in first line: {pipe_concentration:.1%} ({first_line_pipes}/{total_pipes})")
                
                is_effectively_single_line = pipe_concentration > 0.8 and first_line_pipes >= 8
            else:
                is_effectively_single_line = False
            
            if is_effectively_single_line:
                logger.info(f"   Detecting single-line embedded table...")

                # Simple approach: All pipes are in one line, so extract from first to last pipe
                pipe_positions = [i for i, c in enumerate(markdown_content) if c == '|']
                
                if len(pipe_positions) >= len(table_data['headers']) * 2:
                    logger.info(f"   Found {len(pipe_positions)} pipes in content")
                    
                    # Extract from first pipe to last pipe (more aggressive approach)
                    first_pipe = pipe_positions[0]
                    last_pipe = pipe_positions[-1]
                    
                    # Expand to include complete words around pipes
                    start = first_pipe
                    while start > 0 and markdown_content[start - 1].isalnum():
                        start -= 1
                    
                    end = last_pipe + 1
                    while end < len(markdown_content) and markdown_content[end].isalnum():
                        end += 1
                    
                    table_region_raw = markdown_content[start:end]
                    pipes_in_region = table_region_raw.count('|')
                    
                    logger.info(f"   Extracted region: {pipes_in_region} pipes, {len(table_region_raw)} chars")
                    
                    if pipes_in_region >= len(table_data['headers']) * 2:
                        # CRITICAL: Reconstruct newlines in the extracted region
                        # This is essential so parse_markdown_table reads it properly
                        from orchestrator.ui.content_parsers import _reconstruct_table_newlines
                        
                        if table_region_raw.count('\n') == 0:
                            logger.info(f"   Reconstructing newlines in extracted region...")
                            table_region = _reconstruct_table_newlines(table_region_raw)
                        else:
                            table_region = table_region_raw
                        
                        sections["table_content"] = table_region.strip()
                        sections["markdown_content"] = (
                            markdown_content[:start] + " [Table] " + markdown_content[end:]
                        ).strip()
                        extracted = True
                        
                        logger.info(f"   SUCCESS: Extracted {pipes_in_region} of {len(pipe_positions)} pipes")
                        logger.info(f"   Table region now has {table_region.count(chr(10))} newlines")
                        logger.info(f"   Remaining markdown: {sections['markdown_content'].count('|')} pipes")

            
            # Multi-line case (or if single-line extraction failed)
            if not extracted and markdown_content.count('|') > 3:
                logger.info(f"   Trying line-based extraction...")
                
                lines = markdown_content.split('\n')
                table_line_indices = []
                
                for idx, line in enumerate(lines):
                    # Line is table-like if it has multiple pipes and minimal other punctuation
                    pipe_count = line.count('|')
                    
                    # A table row should have pipes equal to or slightly more than headers
                    is_table_line = (pipe_count >= len(table_data['headers']) - 1 and 
                                    pipe_count <= len(table_data['headers']) + 3)
                    
                    # Also check if line contains mostly "table characters": pipes, dashes, spaces
                    table_chars = sum(1 for c in line if c in '|-')
                    total_chars = len(line)
                    table_density = table_chars / total_chars if total_chars > 0 else 0
                    
                    # If high density of table chars and has pipes, it's likely a table row
                    if is_table_line and table_density > 0.3:
                        table_line_indices.append(idx)
                
                logger.info(f"   Found {len(table_line_indices)} potential table lines")
                
                # If we found contiguous table lines, extract them
                if table_line_indices and len(table_line_indices) >= 2:
                    # Make sure they're mostly contiguous (allow 1-2 gaps)
                    first_table_line = min(table_line_indices)
                    last_table_line = max(table_line_indices)
                    
                    # Extract from first to last table line
                    table_lines = [lines[i] for i in range(first_table_line, last_table_line + 1)]
                    table_region = '\n'.join(table_lines)
                    
                    logger.info(f"   ✅ Extracted {len(table_lines)} lines, {table_region.count('|')} pipes")
                    
                    # Remove these lines from markdown
                    remaining_lines = lines[:first_table_line] + lines[last_table_line + 1:]
                    sections["table_content"] = table_region
                    sections["markdown_content"] = '\n'.join(remaining_lines).strip()
                    extracted = True
                    
                    logger.info(f"   ✅ Remaining: {sections['markdown_content'].count('|')} pipes")
            
            # Strategy: If extraction didn't work, try searching for all headers in content
            if not extracted and markdown_content.count('|') > 3:
                logger.info(f"   Trying header/pipe search...")
                
                all_headers_str = ' | '.join(table_data['headers'])
                pipe_positions = [i for i, c in enumerate(markdown_content) if c == '|']
                
                if pipe_positions:
                    logger.info(f"   Found {len(pipe_positions)} pipes, finding header string...")
                    
                    # Find the header string to locate where table starts
                    if all_headers_str in markdown_content:
                        header_pos = markdown_content.find(all_headers_str)
                        logger.info(f"   Header found at position {header_pos}")
                        
                        # From header position, find which pipes surround it
                        # Go back to find the pipe just before the header
                        before_header_pipes = [p for p in pipe_positions if p < header_pos]
                        after_header_pipes = [p for p in pipe_positions if p >= header_pos + len(all_headers_str)]
                        
                        if before_header_pipes and after_header_pipes:
                            start_pipe_idx = before_header_pipes[-1]  # Last pipe before header
                            end_pipe_idx = after_header_pipes[-1]  # Last pipe after headers (includes all rows)
                            
                            logger.info(f"   Table spans pipes at positions {start_pipe_idx} to {end_pipe_idx}")
                            
                            # Back up to include the pipe at start_pipe_idx
                            start = start_pipe_idx
                            end = end_pipe_idx + 1
                            
                            table_region = markdown_content[start:end]
                            
                            logger.info(f"   Extracted region: {table_region.count('|')} pipes, {len(table_region)} chars")
                            
                            if table_region.count('|') >= len(table_data['headers']) * 2:
                                sections["table_content"] = table_region.strip()
                                sections["markdown_content"] = (
                                    markdown_content[:start] + markdown_content[end:]
                                ).strip()
                                extracted = True
                                
                                logger.info(f"   SUCCESS: Extracted {table_region.count('|')} pipes")
                                logger.info(f"   Remaining markdown: {sections['markdown_content'].count('|')} pipes")

                    
                    sections["table_content"] = table_region.strip()
                    sections["markdown_content"] = (
                        markdown_content[:start] + markdown_content[end:]
                    ).strip()
                    extracted = True
                    
                    logger.info(f"   ✅ Remaining: {sections['markdown_content'].count('|')} pipes")
            
            # Final strategy: Brute force - find the highest concentration of pipes
            if not extracted and markdown_content.count('|') > 5:
                logger.info(f"   Trying density-based extraction...")
                
                # Divide content into chunks and find which has the most pipes
                chunk_size = 300
                best_chunk_start = 0
                best_pipe_density = 0
                
                for i in range(0, len(markdown_content) - chunk_size, 100):
                    chunk = markdown_content[i:i + chunk_size]
                    density = chunk.count('|') / len(chunk) if chunk else 0
                    
                    if density > best_pipe_density:
                        best_pipe_density = density
                        best_chunk_start = i
                
                if best_pipe_density > 0.05:  # At least 5% pipes
                    logger.info(f"   Found high-density region at pos {best_chunk_start}")
                    
                    # Found a high-pipe region, extract around it
                    # Find word boundaries
                    start = best_chunk_start
                    while start > 0 and markdown_content[start] not in ' \t\n':
                        start -= 1
                    
                    # Look ahead for where pipes end
                    end = best_chunk_start + chunk_size
                    while end < len(markdown_content) and markdown_content[end] not in ' \t\n':
                        end += 1
                    
                    # Keep extending until we've got the full table
                    while end < len(markdown_content) and markdown_content[end] in '|':
                        end += 1
                    
                    # Extend further if we're in the middle of table data
                    while end < len(markdown_content):
                        if markdown_content[end] == '\n':
                            break
                        if markdown_content[end] == '|':
                            # Continue, we're still in table
                            end += 1
                        else:
                            end += 1
                    
                    table_region = markdown_content[start:end]
                    
                    if table_region.count('|') >= 4:
                        logger.info(f"   ✅ Extracted by density: {table_region.count('|')} pipes")
                        logger.info(f"   Region: {table_region[:100]}...")
                        
                        sections["table_content"] = table_region.strip()
                        sections["markdown_content"] = (
                            markdown_content[:start] + markdown_content[end:]
                        ).strip()
                        extracted = True
                        
                        logger.info(f"   ✅ Remaining: {sections['markdown_content'].count('|')} pipes")
            
            if not extracted and markdown_content.count('|') > 3:
                logger.warning(f"   ⚠️ Could not extract table (pipes still: {markdown_content.count('|')})")
                logger.warning(f"   Content: {markdown_content[:300]}...")
            elif extracted:
                logger.info(f"   ✅ Table extraction complete")




        
        # ===== CLEANUP =====
        sections["markdown_content"] = self._clean_whitespace(sections["markdown_content"])
        
        logger.info(f"  Content split complete:")
        logger.info(f"    - Markdown: {len(sections['markdown_content'])} chars")
        logger.info(f"    - Table: {len(sections['table_content'])} chars")
        
        return sections
    
    def _clean_whitespace(self, text: str) -> str:
        """Remove excessive whitespace and blank lines."""
        import re
        # Remove multiple blank lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove trailing whitespace from each line
        lines = [line.rstrip() for line in text.split('\n')]
        return '\n'.join(lines).strip()
    
    def recommend_block_order(self, blocks_needed: List[str], intent: str = "") -> List[str]:
        """
        Determine optimal order for blocks based on intent.
        
        Args:
            blocks_needed: List of block types to include
            intent: Query intent
            
        Returns:
            Ordered list of block types
        """
        # Define ordering rules
        order_preferences = {
            "comparison": ["markdown", "table", "comparison", "code", "timeline"],
            "explanation": ["markdown", "code", "quote", "timeline"],
            "calculation": ["code", "markdown"],
            "data": ["markdown", "table", "chart"],
            "analytics": ["markdown", "chart", "table"],
            "process": ["timeline", "markdown", "code"],
        }
        
        preferred_order = order_preferences.get(intent, ["markdown", "table", "code", "timeline", "chart"])
        
        # Sort blocks_needed according to preferred order
        ordered = []
        for block_type in preferred_order:
            if block_type in blocks_needed:
                ordered.append(block_type)
        
        # Add any remaining blocks not in preferred order
        for block_type in blocks_needed:
            if block_type not in ordered:
                ordered.append(block_type)
        
        return ordered


# ===== SINGLETON INSTANCE =====

_analyzer_instance = None

def get_content_analyzer() -> ContentAnalyzer:
    """Get singleton content analyzer instance."""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = ContentAnalyzer()
    return _analyzer_instance
