from orchestrator.state import OrchestratorState
from orchestrator.ui.blocks import UIBlock
from orchestrator.ui.block_generator import BlockGenerator
from orchestrator.ui.content_analyzer import get_content_analyzer
from orchestrator.ui.content_parsers import (
    parse_markdown_table,
    parse_code_blocks,
    parse_timeline,
    clean_for_display,
)
from orchestrator.ui.mermaid_generator import get_diagram_by_type
import json
import re
from loguru import logger


# ===== PERFORMANCE: Singleton analyzer instance =====
_content_analyzer = None

def _get_analyzer():
    """Get or create content analyzer instance."""
    global _content_analyzer
    if _content_analyzer is None:
        _content_analyzer = get_content_analyzer()
    return _content_analyzer




def build_ui_blocks(state: OrchestratorState) -> list[UIBlock]:
    """
    Build UI blocks based on intelligent content analysis.
    
    GENERATIVE UI ARCHITECTURE:
    1. Analyze content to detect structure (tables, code, lists, etc.)
    2. Extract structured data from content (robust parsing)
    3. Generate appropriate block types with structured data
    4. Fallback to markdown for unstructured content
    
    Performance-optimized with quick checks and lazy parsing.
    """
    generator = BlockGenerator()
    blocks: list[UIBlock] = []
    analyzer = _get_analyzer()
    
    answer = state.get("answer") or "No answer available."
    detected_intent = state.get("detected_intent", "")
    
    # Debug logging
    logger.info(f"\n{'='*80}")
    logger.info(f"🔨 BUILD_UI_BLOCKS CALLED")
    logger.info(f"  - Content length: {len(str(answer))} chars")
    logger.info(f"  - Detected intent (raw): {repr(detected_intent)}")
    logger.info(f"  - Detected intent type: {type(detected_intent)}")
    logger.info(f"  - Detected intent == 'visual': {detected_intent == 'visual'}")
    logger.info(f"  - Detected intent.lower() == 'visual': {detected_intent.lower() == 'visual' if detected_intent else False}")
    logger.info(f"{'='*80}\n")
    
    # ===== SPECIAL HANDLING: VISUAL INTENT (DIAGRAMS) =====
    if detected_intent and detected_intent.lower() == "visual":
        logger.info(f"  ✅✅✅ VISUAL INTENT DETECTED! Creating diagram blocks...")
        
        # Detect diagram type from content
        content_lower = answer.lower()
        diagram_types = {
            "rag": ["rag", "retrieval augmented generation", "retrieval", "document retrieval"],
            "microservices": ["microservice", "service mesh", "distributed"],
            "ml_pipeline": ["ml pipeline", "machine learning", "training pipeline", "model training"],
            "ci_cd": ["ci/cd", "pipeline", "deployment", "github", "jenkins", "gitlab"],
            "database_schema": ["database", "schema", "relations", "entities", "table"],
            "request_flow": ["request flow", "http", "client-server", "browser"],
        }
        
        detected_diagram_type = "rag"  # default
        for diagram_type, keywords in diagram_types.items():
            if any(keyword in content_lower for keyword in keywords):
                detected_diagram_type = diagram_type
                logger.info(f"    📊 Detected diagram type: {diagram_type}")
                break
        
        # Generate mermaid diagram
        try:
            mermaid_code = get_diagram_by_type(detected_diagram_type)
            logger.info(f"    ✅ Generated mermaid code ({len(mermaid_code)} chars)")
        except Exception as e:
            logger.error(f"    ❌ Failed to generate mermaid code: {e}")
            mermaid_code = get_diagram_by_type("rag")  # fallback
        
        diagram_title = {
            "rag": "RAG System Architecture",
            "microservices": "Microservices Architecture",
            "ml_pipeline": "ML Training Pipeline",
            "ci_cd": "CI/CD Pipeline",
            "database_schema": "Database Schema",
            "request_flow": "HTTP Request Flow",
        }.get(detected_diagram_type, "System Diagram")
        
        logger.info(f"    🎨 Creating mermaid block with title: {diagram_title}")
        mermaid_blk = generator.mermaid_block(
            code=mermaid_code,
            title=diagram_title
        )
        logger.info(f"    ✅ Mermaid block created: type={mermaid_blk.get('type')}, id={mermaid_blk.get('id')}, code_len={len(mermaid_blk.get('code', ''))}")
        blocks.append(mermaid_blk)
        
        # Add markdown explanation
        if answer.strip():
            md_blk = generator.markdown_block(content=answer)
            logger.info(f"    📝 Added markdown explanation block")
            blocks.append(md_blk)
        
        # Add sources
        sources = state.get("sources", [])
        if sources:
            src_blk = generator.sources_detailed_block(sources=sources)
            logger.info(f"    📚 Added sources block ({len(sources)} sources)")
            blocks.append(src_blk)
        
        logger.info(f"  ✅✅✅ RETURNING {len(blocks)} VISUAL BLOCKS: {[b.get('type') for b in blocks]}")
        logger.info(f"{'='*80}\n")
        return blocks
    
    logger.info(f"  ℹ️ Intent is '{detected_intent}' - NOT visual, using default block generation")
    logger.info(f"{'='*80}\n")
    
    # ===== SPECIAL HANDLING: CARD INTENT (FAST CARD VIEW) 🚀 =====
    if detected_intent and detected_intent.lower() == "card":
        logger.info(f"  ✅✅✅ CARD INTENT DETECTED! Creating card blocks (FAST) 🚀...")
        
        # Extract card data from answer text
        # For queries like "show me card view of what is class and method"
        # We'll create individual cards from heading/sections
        sections = re.split(r'^#+\s+', answer, flags=re.MULTILINE)
        
        card_count = 0
        for section in sections[1:]:  # Skip first empty split
            lines = section.strip().split('\n')
            if not lines:
                continue
            
            title = lines[0].strip()
            
            # Extract description: collect text after title until line limit or next marker
            # This handles multi-line descriptions and bullet points
            description_lines = []
            for i, line in enumerate(lines[1:], 1):
                stripped = line.strip()
                
                # Stop at next heading or if we have enough content
                if stripped.startswith('#'):
                    break
                
                # Collect non-empty lines (including bullet points)
                if stripped:
                    description_lines.append(stripped)
                
                # Limit to ~150 chars to avoid huge descriptions
                if sum(len(l) for l in description_lines) > 150:
                    break
            
            # Join and clean up description
            description = " ".join(description_lines) if description_lines else ""
            
            # Remove markdown markers from description if present
            description = re.sub(r'^\s*[-*•]\s+', '', description)  # Remove leading bullet
            description = description[:250]  # Truncate to 250 chars max
            
            if title:
                card_blk = generator.card_block(
                    title=title,
                    description=description if description else None
                )
                logger.info(f"    🎴 Created card: '{title}' ({len(description)} chars)")
                blocks.append(card_blk)
                card_count += 1
        
        # Fallback: If no sections found, try simple line-based extraction
        if card_count == 0:
            logger.info(f"    ℹ️ No markdown sections found, using fallback card creation")
            
            # Try to extract cards from text patterns
            lines = answer.split('\n')
            current_title = ""
            current_content = ""
            
            for line in lines:
                stripped = line.strip()
                
                # Check if line looks like a title (short, bold markers, ends with colon)
                if (stripped.startswith('**') or len(stripped) < 50) and ':' in stripped:
                    if current_title:
                        card_blk = generator.card_block(
                            title=current_title.replace('**', ''),
                            description=current_content[:250] if current_content else None
                        )
                        blocks.append(card_blk)
                        card_count += 1
                    
                    current_title = stripped.replace('**', '').rstrip(':')
                    current_content = ""
                elif stripped:
                    current_content += stripped + " "
            
            # Don't forget last card
            if current_title:
                card_blk = generator.card_block(
                    title=current_title,
                    description=current_content[:250] if current_content else None
                )
                blocks.append(card_blk)
                card_count += 1
        
        # Add sources
        sources = state.get("sources", [])
        if sources:
            src_blk = generator.sources_detailed_block(sources=sources)
            logger.info(f"    📚 Added sources block ({len(sources)} sources)")
            blocks.append(src_blk)
        
        logger.info(f"  ✅✅✅ RETURNING {len(blocks)} CARD BLOCKS ({card_count} cards) 🚀")
        logger.info(f"{'='*80}\n")
        return blocks
    
    logger.info(f"{'='*80}\n")
    
    # ===== REGULAR BLOCK GENERATION FOR NON-VISUAL INTENTS =====
    
    # ===== STEP 1: ANALYZE CONTENT =====
    logger.debug("📊 Analyzing content structure...")
    analysis = analyzer.analyze(text=answer, intent=detected_intent)
    
    logger.info(f"  Analysis result: {len(analysis['blocks_needed'])} block types")
    logger.info(f"  Primary block: {analysis['primary_block']}")
    logger.info(f"  Complexity: {analysis['complexity']}")
    logger.debug(f"  Blocks needed: {analysis['blocks_needed']}")
    
    # ===== STEP 2: GENERATE BLOCKS IN OPTIMAL ORDER =====
    ordered_blocks = analyzer.recommend_block_order(
        analysis['blocks_needed'], 
        intent=detected_intent
    )
    
    logger.debug(f"  Block generation order: {ordered_blocks}")
    
    # Split content by block types (separate markdown from tables/code)
    content_sections = analyzer.split_content_by_blocks(answer, analysis)
    
    # ===== DEBUG: Verify content splitting =====
    logger.debug("=== CONTENT SECTIONS DEBUG ===")
    logger.debug(f"  Original answer pipes: {answer.count('|')}")
    logger.debug(f"  Markdown content pipes: {content_sections['markdown_content'].count('|')}")
    logger.debug(f"  Table content pipes: {content_sections['table_content'].count('|')}")
    if content_sections['markdown_content'].count('|') > 3:
        logger.warning(f"  ⚠️ WARNING: Markdown still has {content_sections['markdown_content'].count('|')} pipes after splitting!")
    logger.debug(f"  Markdown preview: {content_sections['markdown_content'][:100]}...")
    logger.debug(f"  Table preview: {content_sections['table_content'][:100]}...")
    logger.debug("==============================")
    
    # ===== STEP 3: GENERATE EACH BLOCK TYPE =====
    
    for block_type in ordered_blocks:
        try:
            if block_type == "table" and "table" in analysis["parsed_data"]:
                # TABLE BLOCK - Use parsed structured data
                table_data = analysis["parsed_data"]["table"]
                
                # CRITICAL FIX: Re-parse table from extracted region if available
                # (extracted region may have been rebuilt with newlines)
                if content_sections.get("table_content"):
                    logger.info(f"  Re-parsing table from extracted content region...")
                    from orchestrator.ui.content_parsers import parse_markdown_table
                    
                    reparsed = parse_markdown_table(content_sections["table_content"])
                    if reparsed and len(reparsed['rows']) > 0:
                        table_data = reparsed
                        logger.info(f"  Re-parsed table: {len(table_data['rows'])} rows (was {len(analysis['parsed_data']['table']['rows'])})")
                    else:
                        logger.warning(f"  Re-parse failed, using original table data")
                
                logger.info(f"  ✅ Generating table block: {len(table_data['headers'])} columns, {len(table_data['rows'])} rows")
                blocks.append(generator.table_block(
                    headers=table_data["headers"],
                    rows=table_data["rows"],
                    sortable=True,
                    filterable=True
                ))
            
            elif block_type == "code" and "code_blocks" in analysis["parsed_data"]:
                # CODE BLOCKS - May have multiple
                code_blocks = analysis["parsed_data"]["code_blocks"]
                logger.info(f"  ✅ Generating {len(code_blocks)} code block(s)")
                for code_block in code_blocks:
                    blocks.append(generator.code_block(
                        language=code_block["language"],
                        code=code_block["code"],
                        copy_button=True,
                        line_numbers=True
                    ))
            
            elif block_type == "timeline" and "timeline" in analysis["parsed_data"]:
                # TIMELINE BLOCK
                timeline_data = analysis["parsed_data"]["timeline"]
                logger.info(f"  ✅ Generating timeline block: {len(timeline_data)} steps")
                blocks.append(generator.timeline_block(
                    items=timeline_data,
                    direction="vertical"
                ))
            
            elif block_type == "comparison" and "comparison" in analysis["parsed_data"]:
                # COMPARISON BLOCK
                comparison_data = analysis["parsed_data"]["comparison"]
                logger.info(f"  ✅ Generating comparison block")
                blocks.append(generator.comparison_block(
                    left_title=comparison_data["left"]["title"],
                    right_title=comparison_data["right"]["title"],
                    items=comparison_data.get("left", {}).get("items", [])
                ))
            
            elif block_type == "chart" and "chart" in analysis["parsed_data"]:
                # CHART BLOCK
                chart_data = analysis["parsed_data"]["chart"]
                logger.info(f"  ✅ Generating chart block: {len(chart_data['data'])} data points")
                blocks.append(generator.chart_block(
                    chart_type=chart_data["chart_type"],
                    data=chart_data["data"],
                    title=chart_data.get("title", "Data Visualization")
                ))
            
            elif block_type == "quote" and "insights" in analysis["parsed_data"]:
                # QUOTE BLOCKS for key insights
                insights = analysis["parsed_data"]["insights"]
                if insights:
                    logger.info(f"  ✅ Generating quote block with {len(insights)} insights")
                    # Use first insight as quote, rest in markdown
                    blocks.append(generator.quote_block(
                        text=insights[0],
                        style="highlight"
                    ))
            
            elif block_type == "markdown":
                # MARKDOWN BLOCK - Main narrative content
                # Use cleaned content without tables/code if they were extracted
                markdown_content = content_sections.get("markdown_content", answer)
                markdown_content = clean_for_display(markdown_content)
                
                if markdown_content and len(markdown_content.strip()) > 10:
                    logger.info(f"  ✅ Generating markdown block: {len(markdown_content)} chars")
                    logger.debug(f"      Markdown pipes: {markdown_content.count('|')}")
                    logger.debug(f"      Content preview: {markdown_content[:150]}...")
                    blocks.append(generator.markdown_block(
                        content=markdown_content,
                        syntax_highlighting=True
                    ))

        
        except Exception as e:
            logger.error(f"  ❌ Error generating {block_type} block: {e}")
            # Continue with other blocks instead of failing completely
    
    # ===== FALLBACK: If no blocks generated, use markdown =====
    if not blocks:
        logger.warning("  ⚠️ No blocks generated, using fallback markdown")
        blocks.append(generator.markdown_block(
            content=clean_for_display(answer),
            syntax_highlighting=False
        ))
    
    # ===== STEP 4: ADD METADATA BLOCKS =====
    
    # Sources block
    sources = state.get("sources") or []
    if sources:
        logger.info(f"  ✅ Adding sources block: {len(sources)} sources")
        blocks.append(generator.sources_block(sources))
    
    # Reasoning trace (always last, collapsible in UI)
    trace = state.get("trace") or []
    if trace:
        logger.info(f"  ✅ Adding reasoning block: {len(trace)} steps")
        blocks.append(generator.reasoning_block(trace))
    
    # ===== FINAL SUMMARY =====
    logger.info(f"📦 Block generation complete: {len(blocks)} total blocks")
    for i, block in enumerate(blocks, 1):
        block_dict = dict(block)
        logger.debug(f"  Block {i}: type={block_dict.get('type')}, id={block_dict.get('id')}")
    
    return blocks
