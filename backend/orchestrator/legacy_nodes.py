from orchestrator.state import OrchestratorState
from orchestrator.helpers import detect_intent_llm, greet_user_response, llm_response
from api.dependencies import get_rag_chain
from orchestrator.answer_check import is_supported_answer
from orchestrator.validator import validate_answer
from services.weather_service import weather_service
from loguru import logger
import asyncio
import re

# DISABLED: DuckDuckGo removed due to unreliability
# from langchain_community.tools import DuckDuckGoSearchRun
# duckduckgo_tool = DuckDuckGoSearchRun()

# LAZY LOADING: Commenting out global rag_chain to prevent slow startup
# The embedding model (BAAI/bge-large-en-v1.5) takes time to load
# Instead, we load it lazily only when RAG node executes
# rag_chain = get_rag_chain()  # ❌ COMMENTED: Was loading embedding model on import


def _clean_inline_citations(text: str) -> str:
    """Remove inline citations like '(Source: Step 1 (reasoning).)' from text."""
    # Remove inline citations like (Source: ...)
    text = re.sub(r'\s*\(Source:.*?\)\s*', ' ', text)
    # Clean up multiple spaces
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def _fix_inline_tables(text: str) -> str:
    """
    Fix tables that are generated on a single line.
    
    SURGICAL FIX: Only targets inline table patterns, doesn't touch other content.
    
    Example input:  "Intro. | Col1 | Col2 | |---|---| | Data1 | Data2 | | Data3 | Data4 |"
    Example output: "Intro.\n\n| Col1 | Col2 |\n|---|---|\n| Data1 | Data2 |\n| Data3 | Data4 |"
    """
    lines = text.split('\n')
    result = []
    
    for line in lines:
        stripped = line.strip()
        
        # Quick check: does this look like an inline table?
        # Must have: (1) Multiple pipes, (2) Separator pattern |---|
        if '|' in stripped and '|---' in stripped:
            pipe_count = stripped.count('|')
            
            # If 9+ pipes, it's likely an inline table (3+ rows)
            # Normal single table row with 3 columns = 4 pipes
            if pipe_count >= 9:
                # Extract intro text if present (ends with . ! or ?)
                intro_match = re.match(r'^([^|]+[.!?])\s+(\|.*)$', stripped)
                intro_text = ""
                table_text = stripped
                
                if intro_match:
                    intro_text = intro_match.group(1).strip()
                    table_text = intro_match.group(2).strip()
                
                # Add intro with blank line
                if intro_text:
                    result.append(intro_text)
                    result.append('')  # Blank line
                
                # Parse table: Split by | to get cells
                cells = [c.strip() for c in table_text.split('|') if c.strip()]
                
                # Find separator markers (cells that are only dashes)
                # First separator position tells us column count
                num_cols = None
                for i, cell in enumerate(cells):
                    if re.match(r'^-+$', cell.strip()):
                        num_cols = i
                        break
                
                if num_cols and num_cols > 0:
                    # Build rows
                    table_rows = []
                    i = 0
                    while i < len(cells):
                        # Check if next num_cols cells are all separators
                        is_separator_row = all(
                            re.match(r'^-+$', cells[j].strip()) 
                            for j in range(i, min(i + num_cols, len(cells)))
                        )
                        
                        if is_separator_row:
                            # This is a separator row
                            table_rows.append('|' + '|'.join(['---' for _ in range(num_cols)]) + '|')
                            i += num_cols
                        else:
                            # Regular data row
                            row_cells = cells[i:i+num_cols]
                            if len(row_cells) == num_cols:  # Only add complete rows
                                table_rows.append('| ' + ' | '.join(row_cells) + ' |')
                            i += num_cols
                    
                    # Add all table rows
                    result.extend(table_rows)
                else:
                    # Couldn't determine column count - keep original
                    result.append(line)
            else:
                # Not an inline table, keep original
                result.append(line)
        else:
            # No table pattern, keep original
            result.append(line)
    
    return '\n'.join(result)


def _convert_to_markdown_lists(text: str) -> str:
    """
    Convert text descriptions to proper markdown format.
    Handles both clean markdown and inline markdown mixed with text.
    """
    # First, normalize inline markdown markers (##, **) to proper line breaks
    # Pattern: "Text ## Heading" -> "Text\n## Heading"
    text = re.sub(r'([^\n])\s+##\s+', r'\1\n\n## ', text)
    text = re.sub(r'([^\n])\s+###\s+', r'\1\n\n### ', text)
    
    # Convert inline bold markers that might be section starts
    text = re.sub(r'\. \*\*([^*]+)\*\*\s+-\s+', r'.\n\n## \1\n\n- ', text)
    
    # CRITICAL FIX: Handle " - **text**" pattern (inline bullet separators)
    # This converts "Text - **Item 1** - What it does: ... - **Item 2**" 
    # to proper markdown lists with line breaks
    # Match patterns like " - **bold**" and convert to "\n- **bold**"
    # This is safe because - **text** is unlikely to appear in regular prose
    text = re.sub(r'([.!?])\s+-\s+\*\*([^*]+)\*\*', r'\1\n\n- **\2**', text)
    text = re.sub(r'([a-zA-Z0-9])\s+-\s+\*\*([^*]+)\*\*', r'\1\n\n- **\2**', text)
    
    lines = text.split('\n')
    result = []
    in_list = False
    
    for line in lines:
        stripped = line.strip()
        
        # Skip empty lines but preserve them for structure
        if not stripped:
            if result and result[-1]:  # Only add blank if last wasn't blank
                result.append('')
            continue
        
        # Detect bullet points or numbered lists
        if (stripped and stripped[0] in ('-', '*', '•', '+') and len(stripped) > 1 and stripped[1] == ' '):
            # Ensure consistent markdown syntax
            item_text = re.sub(r'^[*•+\-]\s+', '', stripped)
            result.append(f"- {item_text}")
            in_list = True
        
        elif re.match(r'^\d+\.\s+', stripped):
            # Numbered list - convert to unordered
            item_text = re.sub(r'^\d+\.\s+', '', stripped)
            result.append(f"- {item_text}")
            in_list = True
        
        elif stripped.startswith(('#', '##', '###')):
            # Keep headers as-is, add blank line before if in list
            if in_list and result and result[-1]:
                result.append('')
            result.append(line)
            in_list = False
        
        else:
            # Regular text
            if in_list and stripped and not stripped.startswith('#'):
                # Keep in list context
                result.append(line)
            else:
                if in_list:
                    in_list = False
                result.append(line)
    
    return '\n'.join(result)


def _detect_structured_content(text: str) -> bool:
    """Detect if text contains structured content like bullet points or sections."""
    lines = text.split('\n')
    
    # Count various markers
    bullet_count = sum(1 for line in lines if line.strip() and line.strip()[0] in ('-', '*', '•', '+'))
    heading_count = sum(1 for line in lines if line.strip().startswith('#'))
    inline_heading = text.count('##') + text.count('**')  # Inline markdown markers


def _fix_key_insights_formatting(text: str) -> str:
    """
    Fix poorly formatted markdown sections with inline bullets.
    
    Converts:
    "## Heading - item1 - item2 - item3"
    To:
    "## Heading
    - item1
    - item2
    - item3"
    
    Also handles sections that start with colons like:
    "## Details - Definition: - item1 - item2"
    """
    # Pattern 1: "## Heading - item1 - item2 - item3"
    # Match heading followed by dashes and content
    pattern1 = r'(##\s+[^\n:]+?)\s+[-–]\s+([^-]*(?:\s+[-–]\s+[^-]*)*)'
    
    def format_section(match):
        heading = match.group(1).strip()
        items_text = match.group(2)
        
        # Split by dash and clean up each item
        items = re.split(r'\s+[-–]\s+', items_text)
        items = [item.strip() for item in items if item.strip() and len(item.strip()) > 2]
        
        if not items:
            return match.group(0)  # Return original if no items found
        
        # Format as markdown list
        formatted_items = '\n'.join([f"- {item}" for item in items])
        
        return f"{heading}\n{formatted_items}"
    
    text = re.sub(pattern1, format_section, text, flags=re.MULTILINE)
    
    # Pattern 2: Handle colons in headings like "## Details - Definition:"
    # This catches cases where there's a colon at the end of heading part
    # but still has dashes after it
    pattern2 = r'(##\s+[^\n:]+:\s*)\s*[-–]\s+([^-]*(?:\s+[-–]\s+[^-]*)*)'
    
    def format_section_with_colon(match):
        heading = match.group(1).strip()
        items_text = match.group(2)
        
        # Split by dash and clean up each item
        items = re.split(r'\s+[-–]\s+', items_text)
        items = [item.strip() for item in items if item.strip() and len(item.strip()) > 2]
        
        if not items:
            return match.group(0)  # Return original if no items found
        
        # Format as markdown list
        formatted_items = '\n'.join([f"- {item}" for item in items])
        
        return f"{heading}\n{formatted_items}"
    
    text = re.sub(pattern2, format_section_with_colon, text, flags=re.MULTILINE)
    
    return text


def _detect_structured_content(text: str) -> bool:
    """Detect if text contains structured content like bullet points or sections."""
    lines = text.split('\n')
    
    # Count various markers
    bullet_count = sum(1 for line in lines if line.strip() and line.strip()[0] in ('-', '*', '•', '+'))
    heading_count = sum(1 for line in lines if line.strip().startswith('#'))
    inline_heading = text.count('##') + text.count('**')  # Inline markdown markers
    
    # Consider structured if:
    # - Has 3+ bullet points OR 2+ headings (strict)
    # - OR has inline markdown markers with bullet points (more lenient)
    has_bullets = bullet_count >= 3
    has_headings = heading_count >= 2
    has_inline_structure = inline_heading >= 2 and bullet_count >= 2
    
    return has_bullets or has_headings or has_inline_structure


# Nodes for the orchestrator flow
# Intent detection node
def intent_node(state: OrchestratorState):
    state["trace"].append("Analyzing user intent")

    intent = detect_intent_llm(state["query"])
    state["intent"] = intent

    state["trace"].append(f"Detected intent: {intent}")
    return state

def greet_user(state: OrchestratorState):
    """
    Legacy greeting node - routes to enhanced greeting
    """
    return enhanced_greeting_node(state)


# ===== PHASE 0: ENHANCED GREETING HANDLER =====

def enhanced_greeting_node(state: OrchestratorState) -> OrchestratorState:
    """
    Enhanced greeting handler with personality and quick actions
    """
    query = state["query"].lower()
    
    # Determine greeting type
    if any(word in query for word in ["hi", "hello", "hey", "greetings", "hola"]):
        greeting_response = "Hello! 👋 I'm your AI Fashion Assistant. How can I help you style your wardrobe today?"
    elif "how are you" in query or "how do you do" in query:
        greeting_response = "I'm doing great, thank you for asking! Ready to help you look your best. What would you like help with?"
    elif any(word in query for word in ["bye", "goodbye", "see you", "cya"]):
        greeting_response = "Goodbye! Have a stylish day! 👗✨"
    elif any(word in query for word in ["thank", "thanks"]):
        greeting_response = "You're welcome! Happy to help with your fashion needs anytime! 😊"
    else:
        greeting_response = "Hi there! I'm your AI Fashion Assistant. Ask me about outfits, weather, or styling tips!"
    
    state["answer"] = greeting_response
    state["sources"] = []
    state["candidate_source"] = "greet"
    
    # Add simple greeting block (markdown)
    state["blocks"] = [
        {
            "type": "markdown",
            "id": f"greeting_{hash(greeting_response)}",
            "content": greeting_response
        }
    ]
    
    state["trace"].append("✅ Responded with friendly greeting")
    
    return state


# ===== PHASE 0: WEATHER OUTFIT HANDLER =====

async def weather_handler_async(state: OrchestratorState) -> OrchestratorState:
    """
    Weather-based outfit suggestions using OpenWeatherMap API
    Dynamically extracts city from query and fetches real weather data
    """
    state["trace"].append("🌤️ Fetching weather data...")
    
    # Enhanced city extraction
    query = state["query"]
    query_lower = query.lower()
    
    # Comprehensive city list (Indian cities)
    cities = {
        "odisha": "Odisha",
        "bhubaneswar": "Bhubaneswar",
        "balasore": "Balasore",
        "cuttack": "Cuttack",
        "rourkela": "Rourkela",
        "berhampur": "Berhampur",
        "sambalpur": "Sambalpur",
        
        "delhi": "Delhi",
        "new delhi": "New Delhi",
        "bangalore": "Bangalore",
        "bengaluru": "Bengaluru",
        "mumbai": "Mumbai",
        "pune": "Pune",
        "chennai": "Chennai",
        "hyderabad": "Hyderabad",
        "kolkata": "Kolkata",
        "indore": "Indore",
        "ahmedabad": "Ahmedabad",
        "jaipur": "Jaipur",
        "chandigarh": "Chandigarh",
        "lucknow": "Lucknow",
        "srinagar": "Srinagar",
        "kochi": "Kochi",
        "coimbatore": "Coimbatore",
        "visakhapatnam": "Visakhapatnam",
        "nagpur": "Nagpur",
        "patna": "Patna",
        "guwahati": "Guwahati",
        "surat": "Surat",
        "vadodara": "Vadodara",
        "rajkot": "Rajkot",
        "varanasi": "Varanasi",
        "agra": "Agra",
    }
    
    # Extract city from query - look for longest matching city name
    city = "Mumbai"  # Default fallback
    matched_city = ""
    
    for city_key, city_name in cities.items():
        if city_key in query_lower:
            # Prefer longer matches (e.g., "New Delhi" over "Delhi")
            if len(city_key) > len(matched_city):
                matched_city = city_key
                city = city_name
    
    logger.info(f"🌍 Extracted city from query: '{city}'")
    state["trace"].append(f"📍 Location detected: {city}")
    
    # Get weather
    weather = await weather_service.get_current_weather(city)
    
    if not weather:
        state["answer"] = f"Sorry, I couldn't fetch weather information for {city} right now. Please try again."
        state["blocks"] = []
        state["candidate_source"] = "weather"
        state["trace"].append(f"❌ Failed to fetch weather for {city}")
        return state
    
    # Get 7-day forecast
    forecast = await weather_service.get_forecast(city)
    state["trace"].append(f"🌦️ Fetched forecast for {city}: {len(forecast) if forecast else 0} days")
    
    # Get outfit suggestion
    outfit_suggestion = weather_service.get_outfit_suggestion(
        weather["temp"],
        weather["condition"]
    )
    
    # Build response
    state["answer"] = f"Current weather in {weather['city']}: {weather['temp']}°C, {weather['condition']}. {outfit_suggestion}"
    
    # Store weather data for frontend rendering (Phase 3 format)
    state["_weather_data"] = {
        "city": weather["city"],
        "temp": weather["temp"],
        "feels_like": weather.get("feels_like", weather["temp"]),
        "temp_min": weather.get("temp_min"),
        "temp_max": weather.get("temp_max"),
        "condition": weather["condition"],
        "description": weather.get("description", ""),
        "humidity": weather["humidity"],
        "wind_speed": weather["wind_speed"],
        "visibility": weather.get("visibility", 0),
        "pressure": weather.get("pressure"),
        "clouds": weather.get("clouds"),
        "icon": weather.get("icon"),
    }
    
    # Store forecast data for frontend
    if forecast:
        state["_forecast_days"] = forecast
    
    state["data_type"] = "weather"  # Signal to frontend to render weather card
    state["detected_intent"] = "weather"
    
    # Build weather card block - matching frontend WeatherCardBlock structure
    state["blocks"] = [
        {
            "type": "weather_card",
            "id": f"weather_{weather['city']}_{weather['temp']}",
            "weather": {
                "location": weather["city"],
                "temperature": weather["temp"],
                "condition": weather["condition"].lower(),  # sunny, rainy, cloudy, etc.
                "humidity": weather["humidity"],
                "wind_speed": weather["wind_speed"],
                "feels_like": weather.get("feels_like", weather["temp"]),
                "visibility": weather.get("visibility", 0),
                "pressure": weather.get("pressure"),
                "clouds": weather.get("clouds"),
                "description": weather.get("description", ""),
            },
            "recommended_items": [],  # Phase 0: Empty, will be filled in Phase 1
            "forecast_days": forecast  # Include forecast in block as well
        }
    ]
    
    state["sources"] = [{"source": "Weather Service", "city": weather["city"]}]
    state["candidate_source"] = "weather"
    state["trace"].append(f"✅ Weather fetched: {weather['temp']}°C, {weather['condition']}")
    state["trace"].append(f"💡 Outfit advice: {outfit_suggestion}")
    
    return state


def weather_handler_node(state: OrchestratorState) -> OrchestratorState:
    """
    Sync wrapper for weather handler
    LangGraph nodes must be sync, so we run async code with asyncio
    """
    return asyncio.run(weather_handler_async(state))


# ===== PHASE 1: INTENT-BASED DIRECT EXECUTION NODES =====

def calculator_node(state: OrchestratorState) -> OrchestratorState:
    """
    PHASE 1: LLM-powered math query handling.
    
    Delegates math problems to LLM for natural language understanding.
    LLM interprets the query and provides calculation results.
    
    Intent: "calculation"
    Example: "What is 2 + 4 + 6?"
    """
    from generation.llm import get_llm
    
    state["trace"].append("🧮 Math query - delegating to LLM")
    
    try:
        llm = get_llm()
        query = state["query"]
        
        # Simple prompt for math problem solving
        prompt = f"""Answer this math question accurately:

Question: {query}

Provide a clear, concise answer with the result.
Use markdown formatting: ## for headings, - for bullets, `code` for formulas.

Answer:"""
        
        # Get LLM response
        response = llm.invoke(prompt)
        answer_text = response.content if hasattr(response, "content") else str(response)
        
        state["answer"] = answer_text.strip()
        state["trace"].append(f"✅ LLM calculation response received")
        
        state["sources"] = [{"source": "LLM Math Solver", "page": None}]
        state["candidate_source"] = "llm_math"
        
        # Add simple markdown block
        state["blocks"] = [
            {
                "type": "markdown",
                "id": f"calc_{hash(answer_text)}",
                "content": state["answer"]
            }
        ]
        
    except Exception as e:
        logger.error(f"Math node error: {str(e)}")
        state["answer"] = f"I encountered an error: {str(e)}"
        state["sources"] = []
        state["trace"].append(f"❌ Math exception: {str(e)}")
    
    return state


def direct_llm_node(state: OrchestratorState) -> OrchestratorState:
    """
    PHASE 1: Direct LLM response for explanation/factual queries.
    
    Bypasses planner and RAG for queries that don't require document context.
    Uses LLM knowledge directly for faster responses.
    
    Intent: "explanation", or fallback for non-document queries
    Example: "What is photosynthesis?", "Explain quantum computing"
    """
    from generation.llm import get_llm
    
    state["trace"].append("🤖 Direct LLM response (no planning overhead)")
    
    try:
        llm = get_llm()
        
        # Build concise prompt
        prompt = f"""Answer this question clearly and concisely:

Question: {state["query"]}

Provide a brief, accurate answer. Use markdown formatting (## headings, - bullets) for clarity.
Keep it under 200 words unless more detail is necessary.

Answer:"""
        
        response = llm.invoke(prompt)
        answer = response.content if hasattr(response, "content") else str(response)
        
        # Clean up answer
        answer = answer.strip()
        
        state["answer"] = answer
        state["sources"] = [{"source": "LLM Knowledge Base", "page": None}]
        state["candidate_source"] = "llm"
        state["trace"].append("✅ Direct LLM answer generated")
        
        # Add markdown block
        state["blocks"] = [
            {
                "type": "markdown",
                "id": f"llm_{hash(answer)}",
                "content": answer
            }
        ]
        
    except Exception as e:
        logger.error(f"Direct LLM node error: {str(e)}")
        state["answer"] = f"I couldn't generate a response. Please try rephrasing your question."
        state["sources"] = []
        state["trace"].append(f"❌ LLM error: {str(e)}")
    
    return state


def llm_response_node(state: OrchestratorState):
    state["trace"].append("Generating response from LLM")

    response = llm_response(state["query"])
    state["answer"] = response
    state["sources"] = []
    state["candidate_source"] = "greet"

    state["trace"].append("Generated greeting response")
    return state

# RAG document retrieval and answer generation node
def rag_node(state: OrchestratorState):
    state["trace"].append("Searching uploaded documents")

    # LAZY LOADING: Load RAG chain only when needed (first time this node executes)
    rag_chain = get_rag_chain()  # ✅ Loads embedding model here, not on import
    result = rag_chain.run(state["query"])
    answer = result["answer"]
    
    # Extract content from AIMessage if needed
    if hasattr(answer, "content"):
        answer = answer.content

    if answer and is_supported_answer(answer):
        state["answer"] = answer
        # Use the sources directly from the result instead of extracting from context
        state["sources"] = result["sources"]
        state["candidate_source"] = "rag"
        state["trace"].append("Candidate answer found in documents")
    else:
        state["trace"].append("No sufficient information in documents")

    return state


# Answer validation node
def validator_node(state: OrchestratorState):
    state["trace"].append("Validating generated answer")

    if not state["rag_supported"]:
        state["validated"] = False
        state["trace"].append("Skipping validation (no answer)")
        return state

    is_valid = validate_answer(state["query"], state["answer"])
    state["validated"] = is_valid

    if is_valid:
        state["trace"].append("Validator confirmed answer is relevant")
    else:
        state["trace"].append("Validator rejected the answer")

    return state

# Web search fallback node (DISABLED - using LLM fallback instead)
# REASON: DuckDuckGo results were unreliable - LLM training data is more trustworthy
def web_search_node(state: OrchestratorState):
    """DISABLED: Web search via DuckDuckGo removed due to reliability issues"""
    state["trace"].append("[DISABLED] Web search skipped - using LLM fallback")
    return state


# LLM fallback node (DISABLED - to remove LLM API calls)
# REASON: Removing dependency on LLM for fallback responses
# def llm_fallback_node(state: OrchestratorState) -> OrchestratorState:
#     """Use LLM training data when documents don't have answer.
#     
#     This provides high-quality responses based on LLM's knowledge
#     instead of relying on unreliable web search results.
#     """
#     from generation.llm import get_llm
#     
#     state["trace"].append("📚 Falling back to LLM knowledge base")
#     
#     llm = get_llm()
#     
#     try:
#         llm_prompt = f"""Answer this question based on your knowledge:
#
# Question: {state["query"]}
#
# Provide a clear, accurate answer. If you're uncertain, say so."""
#         
#         response = llm.invoke(llm_prompt)
#         answer = response.content if hasattr(response, "content") else str(response)
#         
#         state["answer"] = answer
#         state["sources"] = [{"source": "LLM Knowledge Base", "page": None}]
#         state["candidate_source"] = "llm"
#         state["trace"].append("✓ Answer generated from LLM knowledge base")
#         
#     except Exception as e:
#         state["trace"].append(f"⚠️ LLM fallback error: {str(e)}")
#         state["answer"] = "I couldn't generate a response. Please try rephrasing your question."
#         state["sources"] = []
#         state["candidate_source"] = "error"
#     
#     return state

def llm_fallback_node(state: OrchestratorState) -> OrchestratorState:
    """DISABLED: LLM fallback removed"""
    state["trace"].append("[DISABLED] LLM fallback skipped")
    state["answer"] = "No answer found in documents. LLM fallback disabled."
    state["sources"] = []
    state["candidate_source"] = "disabled"
    return state


def validate_final_answer_node(state: OrchestratorState):
    """
    INDUSTRY-OPTIMIZED: Validate answer with confidence scoring.
    
    Implements early exit pattern: High confidence answers skip retries.
    """
    state["trace"].append("Validating final answer")

    answer = state.get("answer")

    if not answer:
        state["validated"] = False
        state["answer_confidence"] = 0.0
        state["trace"].append("No answer available to validate")
        return state

    # OPTIMIZED: Validate returns both validity and confidence
    is_valid, confidence = validate_answer(state["query"], answer)
    state["validated"] = is_valid
    state["answer_confidence"] = confidence  # Store for early exit decision

    if is_valid:
        state["trace"].append(f"✓ Answer validated (confidence: {confidence:.2f})")
    else:
        state["trace"].append(f"⚠️ Answer failed validation (confidence: {confidence:.2f})")

    return state


# WearDoor handling node
def weardoor_node(state: OrchestratorState):
    state["trace"].append("Routing to WearDoor logic")

    state["answer"] = "WearDoor suggestions will be added soon."
    state["sources"] = []

    return state


# ===== NEW: TOOL-BASED AGENTIC FLOW NODES =====

def detector_node(state: OrchestratorState) -> OrchestratorState:
    """
    Hybrid Path Detector - Routes queries to simple or complex execution.
    
    V2 ARCHITECTURE:
    - Pattern-based detection (greetings, FAQs, weather) → SIMPLE path
    - Research/comparison queries → COMPLEX path (planner → executor → aggregator)
    - Generates answer directly for SIMPLE queries
    - Just classifies for COMPLEX queries (planner will handle)
    
    Key Differences from V1:
    - Sets execution_type ("simple" or "complex")
    - For simple queries: generates answer + populates content_data
    - Returns early for simple queries (no planner needed)
    - All responses use standardized content_data format
    """
    from orchestrator.detector import detect_if_simple_query, get_query_complexity
    from generation.llm import get_llm
    from datetime import datetime
    
    query_id = state.get("query_id")
    query = state["query"]
    
    logger.info(f"\n{'='*80}")
    logger.info(f"🔍 DETECTOR NODE")
    logger.info(f"  Query ID: {query_id}")
    logger.info(f"  Query: {query[:80]}...")
    logger.info(f"{'='*80}\n")
    
    # ===== CLASSIFICATION =====
    is_simple, query_type = detect_if_simple_query(query)
    complexity = get_query_complexity(query)
    
    state["lightweight_detected"] = query_type
    state["query_complexity"] = complexity
    state["execution_type"] = "simple" if is_simple else "complex"
    
    state["trace"].append(f"[{datetime.now().isoformat()}] Detector: type={query_type}, complexity={complexity}")
    
    logger.info(f"Classification: {query_type} | Complexity: {complexity} | Execution: {state['execution_type']}")
    
    # ===== SIMPLE PATH: Generate answer directly =====
    if is_simple:
        logger.info(f"  → SIMPLE PATH DETECTED")
        
        state["detected_intent"] = query_type  # greeting, weather, faq
        state["confidence_reasoning"] = f"Pattern-based detection: {query_type}"
        state["answer_confidence"] = 0.95  # High confidence for simple queries
        
        # Generate response based on type
        try:
            if query_type == "greeting":
                answer = _handle_greeting_response(query)
                state["answer"] = answer
                state["content_data"] = {
                    "type": "markdown",
                    "data": {"text": answer}
                }
                state["sources"] = []
                logger.info(f"  → Greeting handled (confidence: 0.95)")
                
            elif query_type == "weather":
                answer = _handle_weather_simple(query, state)
                if answer:
                    state["answer"] = answer
                    state["content_data"] = {
                        "type": "weather",
                        "data": state.get("_weather_data", {})
                    }
                else:
                    # Fallback if weather service fails
                    state["execution_type"] = "complex"
                    state["detected_intent"] = None
                    logger.info(f"  → Weather service failed, routing to COMPLEX path")
                    
            elif query_type == "faq":
                # Use LLM for FAQ answers (quick synthesis)
                llm = get_llm()
                response = llm.invoke(f"Answer this FAQ question briefly (1-2 sentences): {query}")
                answer = response.content if hasattr(response, "content") else str(response)
                state["answer"] = answer.strip()
                state["content_data"] = {
                    "type": "factual",
                    "data": {"fact": answer.strip()}
                }
                state["sources"] = []
                logger.info(f"  → FAQ answered via LLM (confidence: 0.85)")
                state["answer_confidence"] = 0.85
                
        except Exception as e:
            logger.error(f"Error in simple path: {str(e)}", exc_info=True)
            state["execution_type"] = "complex"
            state["detected_intent"] = None
            state["trace"].append(f"Error in simple path: {str(e)}, routing to complex")
        
        state["trace"].append(f"Simple path: answer generated, confidence={state.get('answer_confidence')}")
    
    # ===== COMPLEX PATH: Just classify, planner will handle =====
    else:
        logger.info(f"  → COMPLEX PATH DETECTED")
        state["detected_intent"] = None  # Will be set by planner/aggregator
        state["confidence_reasoning"] = f"Research pattern detected: {complexity} complexity"
        state["answer_confidence"] = 0.0  # Will be set by aggregator
        state["trace"].append(f"Complex path: routing to planner for {complexity} query")
    
    logger.info(f"{'='*80}\n")
    
    return state


def _handle_greeting_response(query: str) -> str:
    """Generate greeting response."""
    query_lower = query.lower().strip()
    
    # Goodbye
    if any(w in query_lower for w in ["bye", "goodbye", "farewell", "see you"]):
        responses = [
            "Goodbye! Have a great day! 👋",
            "See you later! 🙌",
            "Take care! 💙",
        ]
    # How are you
    elif any(w in query_lower for w in ["how are you", "how do you", "what's up"]):
        responses = [
            "I'm doing great, thanks for asking! How can I help you today? 😊",
            "Doing well! Ready to assist. What do you need? 👍",
        ]
    # Thank you
    elif any(w in query_lower for w in ["thank", "thanks"]):
        responses = [
            "You're welcome! Happy to help! 😊",
            "My pleasure! Anything else? 🙌",
        ]
    # Basic greetings
    else:
        responses = [
            "Hi there! How can I assist you? 👋",
            "Hello! What can I help you with? 😊",
            "Hey! What's on your mind? 🤔",
        ]
    
    import random
    return random.choice(responses)


def _handle_weather_simple(query: str, state: OrchestratorState) -> str:
    """Handle simple weather queries."""
    try:
        # Extract location if mentioned
        location = "current"  # Default to user's current location
        
        if any(place in query.lower() for place in ["new york", "ny", "london", "tokyo", "paris", "la", "los angeles"]):
            # Simple hardcoded locations for demo
            location = query.lower()
            for place in ["new york", "london", "tokyo", "paris", "la", "los angeles"]:
                if place in location:
                    location = place.title()
                    break
        
        # Get weather
        weather_data = weather_service.get_weather(location)
        
        if weather_data:
            state["_weather_data"] = weather_data
            
            current = weather_data.get("current", {})
            temp = current.get("temperature", "N/A")
            condition = current.get("condition", "N/A")
            humidity = current.get("humidity", "N/A")
            
            # Build markdown answer
            answer = f"""**{location}**
            
Current Conditions:
- Temperature: {temp}°C
- Condition: {condition}
- Humidity: {humidity}%

"""
            # Add outfit suggestion if available
            forecast = weather_data.get("forecast", {})
            if forecast:
                answer += f"\n**Outfit Suggestion**: {forecast.get('outfit_suggestion', 'Dress comfortably!')}"
            
            return answer.strip()
    except Exception as e:
        logger.error(f"Weather service error: {str(e)}")
    
    return None



def simple_query_node(state: OrchestratorState) -> OrchestratorState:
    """
    INDUSTRY-OPTIMIZED: Handle simple queries directly using appropriate tool.
    
    Handles:
    - "greeting" type: Use generate_greeting tool (instant response)
    - "weather" type: Pass through to weather_handler (via routing)
    - "faq" type: Single RAG search (skip planner, go straight to executor)
    
    This implements early-exit pattern like ChatGPT/Gemini for quick queries.
    """
    from orchestrator.tools import get_tool
    
    state["trace"].append("⚡ Handling simple query directly")
    
    query_type = state.get("lightweight_detected")
    
    if query_type == "greeting":
        state["trace"].append("Using greeting tool")
        tool = get_tool("generate_greeting")
        
        try:
            answer = tool.invoke(state["query"])
            state["answer"] = answer
            state["sources"] = []
            state["candidate_source"] = "greeting"
            state["validated"] = True  # No validation needed for greetings
            state["answer_confidence"] = 0.95  # High confidence
            state["trace"].append("✓ Greeting generated")
            
        except Exception as e:
            state["trace"].append(f"⚠️ Greeting tool error: {str(e)}")
            state["answer"] = "Hi there! How can I help you?"
            state["validated"] = True
            state["answer_confidence"] = 0.8
    
    elif query_type == "weather":
        # PHASE 0: Weather queries pass through to weather_handler
        # Don't process here, let routing handle it
        state["trace"].append("☁️ Weather query detected: routing to weather_handler")
        # Don't set answer here - let weather_handler do it
        return state
    
    elif query_type == "faq":
        # OPTIMIZED: FAQ queries skip planner and use single-step RAG
        # This implements the "early exit" pattern used by Gemini/ChatGPT
        state["trace"].append("📌 FAQ detected: Single-step RAG (skip planner)")
        
        # Create 1-step plan directly
        state["plan"] = [{
            "tool": "rag_search",
            "input": state["query"],
            "reason": "Direct FAQ lookup in documents"
        }]
        
        # Skip planner, go straight to executor
        state["execution_mode"] = "multi_step"
        state["trace"].append("✓ Plan created: 1 step")
        
        # Will be handled by executor_node
        return state
    
    else:
        # Fallback for other simple types
        state["trace"].append(f"Handling {query_type} (fallback)")
        state["answer"] = "How can I assist you?"
        state["sources"] = []
        state["validated"] = True
        state["answer_confidence"] = 0.5
    
    return state


def planner_node(state: OrchestratorState) -> OrchestratorState:
    """
    INDUSTRY-OPTIMIZED LLM-based planner with adaptive complexity scaling.
    
    Validates against: ChatGPT (1-8 steps), Gemini (2-8 steps), Claude (1-6 steps)
    
    Responsibilities:
    - Analyze query complexity (trivial/simple/complex/very_complex)
    - Determine adaptive step count (1-5, not fixed 1-3)
    - Select appropriate tools for each step
    - Generate structured plan as JSON
    - Handle planning failures gracefully
    - Adjust strategy on retry (iteration > 0)
    """
    from orchestrator.tools import get_available_tools
    from orchestrator.detector import get_query_complexity, estimate_required_steps
    from generation.llm import get_llm
    import json
    
    state["trace"].append("🧠 Planning multi-step approach")
    
    llm = get_llm()
    current_iteration = state.get("iteration", 0)
    
    # INDUSTRY-VALIDATED: Calculate complexity and adaptive steps
    query_complexity = get_query_complexity(state["query"])
    min_steps, max_steps = estimate_required_steps(query_complexity)
    
    state["query_complexity"] = query_complexity
    state["trace"].append(f"📊 Query complexity: {query_complexity} (suggested: {min_steps}-{max_steps} steps)")
    
    # Adjust prompt based on retry iteration
    retry_context = ""
    retry_max = 3 if query_complexity in ["simple", "complex"] else 5
    
    if current_iteration > 0:
        retry_context = f"""
This is attempt {current_iteration + 1} of {retry_max}.
Previous attempt(s) produced suboptimal results.
Try a DIFFERENT strategy - consider alternative tools or step order.
"""
        state["max_iterations"] = retry_max
    
    # OPTIMIZED: Dynamic step guidance based on complexity
    if min_steps > 0:
        step_guidance = f"Break down this {query_complexity} query into {min_steps}-{max_steps} executable steps."
    else:
        step_guidance = "This query is trivial and doesn't need planning."
    
    planner_prompt = f"""You are an AI planner. {step_guidance}

{retry_context}

Available tools: {get_available_tools()}

IMPORTANT INSTRUCTIONS FOR MULTI-STEP PLANS:
- When referencing results from previous steps, use <result_N> format
- Example: For step 1 result, write "<result_1>" (not "[result of step 1]")
- For step 2 result, write "<result_2>", etc.

Output ONLY valid JSON (no markdown):
[{{"tool": "tool_name", "input": "what to search (use <result_N> for previous steps)", "reason": "why"}}, ...]

Query: {state["query"]}"""
    
    logger.debug(f"Planner prompt (complexity={query_complexity}, steps={min_steps}-{max_steps}):\n{planner_prompt}")
    
    try:
        logger.debug("Invoking LLM for planning...")
        response = llm.invoke(planner_prompt)
        
        # Debug logging - detailed response inspection
        logger.debug(f"Planner response type: {type(response)}")
        logger.debug(f"Planner response object: {response}")
        
        # Extract content from various possible formats
        response_text = ""
        
        # Check for content attribute first
        if hasattr(response, "content") and response.content:
            response_text = response.content
            logger.debug(f"Extracted from .content: {response_text[:100]}")
        
        # Check for tool_calls (might be using function calling)
        elif hasattr(response, "tool_calls") and response.tool_calls:
            logger.warning("LLM returned tool_calls instead of text - this is unexpected for planner")
            logger.debug(f"Tool calls: {response.tool_calls}")
            response_text = ""
        
        # Check for additional_kwargs (e.g., function_call)
        elif hasattr(response, "additional_kwargs") and response.additional_kwargs:
            logger.warning(f"LLM returned additional_kwargs: {response.additional_kwargs}")
            response_text = ""
        
        # Fallback to string conversion
        if not response_text:
            response_text = str(response)
            logger.debug(f"Using str() conversion: {response_text[:100]}")
        
        logger.debug(f"Planner response text: {response_text[:200]}")
        
        # Handle empty response
        if not response_text or not response_text.strip():
            logger.error(f"Empty response from planner LLM - response object: {response}")
            state["trace"].append("⚠️ Plan parsing failed: Empty response from LLM")
            # Fallback: Single RAG search
            state["plan"] = [{
                "tool": "rag_search",
                "input": state["query"],
                "reason": "Fallback: Direct document search"
            }]
            state["trace"].append("Using fallback single-step plan")
            return state
        
        # Clean response (remove markdown if present)
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        logger.debug(f"Cleaned response: {response_text[:200]}")
        
        # Parse JSON
        plan = json.loads(response_text)
        
        # Validate plan structure
        if not isinstance(plan, list) or len(plan) == 0:
            raise ValueError("Plan must be non-empty list")
        
        for step in plan:
            if not isinstance(step, dict) or "tool" not in step or "input" not in step:
                raise ValueError("Each step must have 'tool' and 'input'")
        
        state["plan"] = plan
        state["trace"].append(f"✓ Plan generated: {len(plan)} steps")
        state["trace"].extend([f"  Step {i+1}: {step['tool']} - {step.get('reason', '')}" for i, step in enumerate(plan)])
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing failed. Response text: '{response_text}'")
        logger.error(f"JSON error details: {str(e)}")
        state["trace"].append(f"⚠️ Plan parsing failed: {str(e)}")
        # Fallback: Single RAG search
        state["plan"] = [{
            "tool": "rag_search",
            "input": state["query"],
            "reason": "Fallback: Direct document search"
        }]
        state["trace"].append("Using fallback single-step plan")
        
    except Exception as e:
        state["trace"].append(f"⚠️ Planning error: {str(e)}")
        # Fallback plan
        state["plan"] = [{
            "tool": "rag_search",
            "input": state["query"],
            "reason": "Fallback: Error in planning"
        }]
    
    return state


def executor_node(state: OrchestratorState) -> OrchestratorState:
    """
    Execute multi-step plan sequentially with tool chaining support.
    
    Responsibilities:
    - Execute each step in the plan
    - Substitute <result_N> references from previous steps
    - Handle tool execution errors gracefully
    - Track tool sources for attribution
    - Store all results for aggregation
    """
    from orchestrator.tools import get_tool
    
    state["trace"].append("⚙️ Executing multi-step plan")
    
    plan = state.get("plan", [])
    if not plan:
        state["trace"].append("⚠️ No plan to execute")
        return state
    
    steps = []
    previous_results = {}  # Maps step index to result
    
    for step_idx, step in enumerate(plan, 1):
        tool_name = step.get("tool")
        tool_input = step.get("input", "")
        reason = step.get("reason", "")
        
        state["trace"].append(f"  Step {step_idx}/{len(plan)}: {tool_name}")
        
        # ===== TOOL CHAINING: Substitute <result_N> references =====
        # FALLBACK: Normalize old format [result of step N] to <result_N>
        import re
        tool_input = re.sub(r'\[result of step (\d+)\]', r'<result_\1>', tool_input)
        
        for prev_idx in range(1, step_idx):
            placeholder = f"<result_{prev_idx}>"
            if placeholder in tool_input:
                prev_result = previous_results.get(prev_idx, "")
                # Truncate very long results to avoid token explosion
                if len(str(prev_result)) > 2000:
                    prev_result = str(prev_result)[:2000] + "...[truncated]"
                tool_input = tool_input.replace(placeholder, str(prev_result))
                state["trace"].append(f"    Substituted {placeholder}")
        
        # ===== EXECUTE TOOL =====
        # SPECIAL HANDLING for rag_search to preserve sources
        if tool_name == "rag_search":
            try:
                from api.dependencies import get_rag_chain
                rag_chain = get_rag_chain()
                rag_result = rag_chain.run(tool_input)
                
                result = rag_result.get("answer", "")
                # Handle AIMessage objects
                if hasattr(result, "content"):
                    result = result.content
                
                # IMPORTANT: Store sources for this step in a sources detail map
                step_sources = rag_result.get("sources", [])
                if "_step_sources" not in state:
                    state["_step_sources"] = {}
                state["_step_sources"][step_idx] = step_sources
                
                state["trace"].append(f"    ✓ RAG search complete, found {len(step_sources)} sources")
                
            except Exception as e:
                result = f"Error during RAG search: {str(e)[:100]}"
                state["trace"].append(f"    ❌ RAG Error: {str(e)[:80]}")
        else:
            tool_func = get_tool(tool_name)
            
            if not tool_func:
                result = f"ERROR: Tool '{tool_name}' not found"
                state["trace"].append(f"    ❌ Tool not found")
            else:
                try:
                    # Call tool with appropriate parameters
                    if tool_name == "extract_info":
                        # extract_info needs two params
                        if "," in tool_input:
                            text, info_type = tool_input.split(",", 1)
                            result = tool_func.invoke({"text": text.strip(), "info_type": info_type.strip()})
                        else:
                            result = tool_func.invoke({"text": tool_input, "info_type": "information"})
                    elif tool_name == "reasoning":
                        # reasoning needs input and optional instruction
                        if ", instruction:" in tool_input:
                            text, instr = tool_input.split(", instruction:", 1)
                            result = tool_func.invoke({"input_text": text.strip(), "instruction": instr.strip()})
                        else:
                            result = tool_func.invoke({"input_text": tool_input, "instruction": ""})
                    else:
                        # Most tools just need a single string input
                        result = tool_func.invoke(tool_input)
                    
                    state["trace"].append(f"    ✓ Result: {str(result)[:100]}...")
                    
                except Exception as e:
                    result = f"ERROR executing {tool_name}: {str(e)[:100]}"
                    state["trace"].append(f"    ❌ Error: {str(e)[:80]}")
        
        # Store result and source mapping
        previous_results[step_idx] = result
        state["tool_sources"][step_idx] = tool_name
        
        # ===== CAPTURE STRUCTURED DATA FOR FRONTEND =====
        # If weather_search tool was used, parse and store JSON data for frontend
        if tool_name == "weather_search":
            try:
                import json
                weather_json = json.loads(result)
                if "error" not in weather_json:
                    # Store weather data for frontend to render as card
                    state["_weather_data"] = weather_json
                    state["data_type"] = "weather"  # Signal to frontend
                    
                    # Also capture forecast data if available
                    if "forecast_days" in weather_json:
                        state["_forecast_days"] = weather_json.pop("forecast_days")
                        state["trace"].append(f"    🌦️ Weather + 7-day forecast captured for UI rendering")
                    else:
                        state["trace"].append(f"    🌦️ Weather data captured for UI rendering")
            except (json.JSONDecodeError, Exception) as e:
                logger.debug(f"Could not parse weather JSON: {e}")
        
        steps.append({
            "step": step_idx,
            "tool": tool_name,
            "input": tool_input[:200] + "..." if len(tool_input) > 200 else tool_input,
            "result": result,
            "reason": reason,
        })
    
    state["steps"] = steps
    state["trace"].append(f"✓ Executed {len(steps)} steps")
    
    return state


def _get_structured_output_prompt(detected_intent: str, query: str, steps_text: str) -> str:
    """
    Generate a prompt that asks the LLM to return structured JSON output.
    ALWAYS returns a prompt - handles ALL intent types.
    Avoids error-prone markdown parsing.
    """
    
    if detected_intent == "comparison":
        return f"""Answer this comparison query with STRUCTURED JSON output.

Query: {query}

Data:
{steps_text}

You MUST respond with valid JSON in this EXACT format (NO MARKDOWN, NO CODE BLOCKS):
{{
  "summary": "One sentence summary of the comparison",
  "table": {{
    "columns": ["Feature", "Item1 Name", "Item2 Name"],
    "rows": [
      ["Feature name 1", "value", "value"],
      ["Feature name 2", "value", "value"]
    ]
  }},
  "insights": ["First key insight", "Second key insight"]
}}

RULES: Return ONLY JSON. Use actual item names. Same # of values per row. Concise insights.

JSON response:"""

    elif detected_intent in ["table", "data"]:
        return f"""Answer with STRUCTURED JSON showing data in a table.

Query: {query}

Data:
{steps_text}

You MUST respond with valid JSON in this EXACT format (NO MARKDOWN, NO CODE BLOCKS):
{{
  "summary": "Brief explanation of what the table shows",
  "table": {{
    "title": "Optional table title",
    "columns": ["Column1", "Column2", "Column3"],
    "rows": [
      ["value1", "value2", "value3"],
      ["value1", "value2", "value3"]
    ]
  }}
}}

RULES: Return ONLY JSON. Concise summary. Consistent row structure.

JSON response:"""

    elif detected_intent == "list":
        return f"""Answer with STRUCTURED JSON showing items in a list.

Query: {query}

Data:
{steps_text}

You MUST respond with valid JSON in this EXACT format (NO MARKDOWN, NO CODE BLOCKS):
{{
  "summary": "Brief introduction to the list",
  "items": [
    {{"name": "Item 1", "description": "Brief description"}},
    {{"name": "Item 2", "description": "Brief description"}}
  ]
}}

RULES: Return ONLY JSON. Brief descriptions (1 sentence). 5-10 items.

JSON response:"""

    else:
        # For explanation, research, and other intents: return structured explanation format
        return f"""Answer this query with STRUCTURED JSON output.

Query: {query}

Information:
{steps_text}

You MUST respond with valid JSON in this EXACT format (NO MARKDOWN, NO CODE BLOCKS):
{{
  "summary": "One sentence direct answer to the query",
  "explanation": "2-3 paragraph detailed explanation",
  "key_points": [
    "First key point",
    "Second key point",
    "Third key point"
  ],
  "examples": [
    "Brief example 1",
    "Brief example 2 (optional)"
  ]
}}

RULES: Return ONLY JSON. Start with direct answer. Use clear explanation. List actionable key points.

JSON response:"""



def _parse_structured_output(llm_response: str, detected_intent: str) -> tuple:
    """
    Parse the LLM's structured JSON response.
    Returns: (content_data, human_readable_answer)
    Handles: comparison, table, list, explanation, research, and other intents
    """
    import json
    
    try:
        # Try to extract JSON from response (in case LLM wraps it in markdown)
        response_text = llm_response.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```"):
            # Find first { and last }
            start = response_text.find('{')
            end = response_text.rfind('}')
            if start != -1 and end != -1:
                response_text = response_text[start:end+1]
        
        data = json.loads(response_text)
        
        # Build content_data based on intent
        if detected_intent == "comparison":
            content_data = {
                "type": "comparison",
                "data": {
                    "columns": data["table"]["columns"],
                    "rows": data["table"]["rows"]
                }
            }
            
            # Generate human-readable answer
            answer = f"{data['summary']}\n\n"
            answer += "**Key Insights:**\n"
            for insight in data.get("insights", []):
                answer += f"- {insight}\n"
            
            return content_data, answer.strip()
        
        elif detected_intent in ["table", "data"]:
            content_data = {
                "type": "table",
                "data": {
                    "title": data["table"].get("title"),
                    "columns": data["table"]["columns"],
                    "rows": data["table"]["rows"]
                }
            }
            
            answer = data.get("summary", "")
            return content_data, answer.strip()
        
        elif detected_intent == "list":
            # Could be rendered as markdown or as structured items
            content_data = {
                "type": "markdown",
                "data": {
                    "text": data.get("summary", "") + "\n\n" + "\n".join([
                        f"- **{item['name']}**: {item['description']}"
                        for item in data.get("items", [])
                    ])
                }
            }
            
            answer = content_data["data"]["text"]
            return content_data, answer.strip()
        
        else:
            # For explanation, research, and other intents: use markdown format
            content_data = {
                "type": "markdown",
                "data": {
                    "text": _format_explanation_response(data)
                }
            }
            
            # Use summary as the direct answer
            answer = data.get("summary", "Direct answer provided above.")
            return content_data, answer.strip()
    
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        logger.warning(f"Failed to parse structured output: {e}")
        return None, None


def _format_explanation_response(data: dict) -> str:
    """Format explanation/research response from structured JSON into markdown."""
    result = []
    
    # Add summary
    if "summary" in data:
        result.append(f"**Summary:** {data['summary']}")
    
    # Add explanation
    if "explanation" in data:
        result.append(f"\n{data['explanation']}")
    
    # Add key points
    if "key_points" in data and data["key_points"]:
        result.append("\n**Key Points:**")
        for point in data["key_points"]:
            result.append(f"- {point}")
    
    # Add examples
    if "examples" in data and data["examples"]:
        result.append("\n**Examples:**")
        for example in data["examples"]:
            result.append(f"- {example}")
    
    return "\n".join(result)



def aggregator_node(state: OrchestratorState) -> OrchestratorState:
    """
    Aggregate results from all execution steps into a final answer.
    
    Responsibilities:
    - Combine all step results coherently
    - Use LLM to synthesize information (except for calculations)
    - Extract and map sources per tool
    - Handle aggregation failures gracefully
    - Special handling for calculation queries
    """
    from generation.llm import get_llm
    
    state["trace"].append("📊 Aggregating step results")
    
    steps = state.get("steps", [])
    detected_intent = state.get("detected_intent", "")
    
    # ===== AUTO-DETECT INTENT FROM QUERY IF NOT SET =====
    # Analyze query keywords to infer intent for format rendering
    if not detected_intent:
        query_lower = state.get("query", "").lower()
        
        # Check for explicit format requests
        if any(word in query_lower for word in ["table", "tabular", "show in table"]):
            detected_intent = "table"
            state["trace"].append("🎯 Intent inferred from query: table view requested")
        elif any(word in query_lower for word in ["compare", "vs", "difference", "pros and cons", "comparison", "versus"]):
            detected_intent = "comparison"
            state["trace"].append("🎯 Intent inferred from query: comparison requested")
        elif any(word in query_lower for word in ["list", "summarize", "items"]) and "table" not in query_lower:
            detected_intent = "list"
            state["trace"].append("🎯 Intent inferred from query: list format")
        else:
            detected_intent = "explanation"
            state["trace"].append("🎯 Intent defaulted to: explanation")
        
        state["detected_intent"] = detected_intent
    
    if not steps:
        state["trace"].append("⚠️ No steps to aggregate")
        state["answer"] = "No results to aggregate."
        state["sources"] = []
        return state
    
    # ===== SPECIAL HANDLING FOR CALCULATION QUERIES =====
    if detected_intent == "calculation" and all(step["tool"] == "calculator" for step in steps):
        state["trace"].append("📐 Special handling for calculation query")
        
        # Build calculation steps display
        calc_steps = []
        final_result = None
        
        for i, step in enumerate(steps, 1):
            input_expr = step.get("input", "").strip()
            result = step.get("result", "").strip()
            reason = step.get("reason", "")
            
            calc_steps.append(f"**Step {i}**: {reason}\n  Expression: `{input_expr}`\n  Result: **{result}**")
            final_result = result
        
        # Create answer with calculation steps
        answer = "\n\n".join(calc_steps)
        if final_result:
            answer += f"\n\n**Final Answer: {final_result}**"
        
        state["answer"] = answer
        state["trace"].append("✓ Calculation results formatted")
        
        # Populate block_generation_context with code snippet for code block
        original_inputs = []
        for step in steps:
            original_inputs.append(step.get("input", "").strip())
        
        # Create a code snippet showing the calculation
        code_snippet = "\n".join([
            f"# Step {i}: {step.get('reason', '')}\n{step.get('input', '')}"
            for i, step in enumerate(steps, 1)
        ])
        
        state["block_generation_context"] = {
            "code_snippet": {
                "code": code_snippet,
                "language": "python"
            }
        }
        
        state["sources"] = []
        state["candidate_source"] = "calculator"
        return state
    
    # ===== NORMAL AGGREGATION FOR OTHER INTENTS =====
    steps_text = "\n\n".join([
        f"Step {step['step']} ({step['tool']}) - {step.get('reason', '')}:\n{step['result']}"
        for step in steps
    ])
    
    llm = get_llm()
    
    # ===== CHECK IF STRUCTURED OUTPUT SHOULD BE USED =====
    structured_prompt = _get_structured_output_prompt(detected_intent, state["query"], steps_text)
    
    if structured_prompt:
        # Use structured JSON output approach
        state["trace"].append(f"📋 Using structured JSON output for {detected_intent}")
        
        try:
            response = llm.invoke(structured_prompt)
            llm_response = response.content if hasattr(response, "content") else str(response)
            
            logger.debug(f"=== LLM STRUCTURED RESPONSE ===")
            logger.debug(llm_response[:500])
            
            # Parse the structured output
            content_data, answer = _parse_structured_output(llm_response, detected_intent)
            
            if content_data and answer:
                # Success! Use structured data
                state["answer"] = answer
                state["_formatted_response"] = {
                    "content_data": content_data  # Single dict, not array
                }
                state["trace"].append("✓ Structured JSON response parsed successfully")
                logger.info(f"✅ Structured output: type={content_data['type']}")
            else:
                # Parsing failed, fall back to using LLM response as-is
                state["answer"] = llm_response
                state["trace"].append("⚠️ JSON parsing failed, using raw response")
                logger.warning("Failed to parse structured output, using raw LLM response")
        
        except Exception as e:
            state["trace"].append(f"⚠️ Structured output error: {str(e)}")
            logger.error(f"Error in structured output: {e}")
            # Fall back to basic concatenation
            fallback = "\n\n".join([f"{step['tool']}: {step['result']}" for step in steps])
            state["answer"] = fallback.strip()
    
    # ===== NORMAL AGGREGATION FOR OTHER INTENTS (MARKDOWN) =====
    # NOTE: This is now just a fallback - structured JSON output is preferred
    else:
        aggregator_prompt = f"""Answer this query CONCISELY and DIRECTLY.

Query: {state["query"]}

Information:
{steps_text}

STRUCTURE:
- Brief opening sentence
- Main content (organized with headings/bullets)
- Optional: 1-2 key takeaways

CRITICAL INSTRUCTIONS:
- Be BRIEF - keep total response under 300 words
- Answer the SPECIFIC question asked
- Use bullet points for clarity
- Use ## headings to organize (max 2-3 sections)
- Start with a direct answer, then provide details

Your concise answer:"""
    
        try:
            response = llm.invoke(aggregator_prompt)
            answer = response.content if hasattr(response, "content") else str(response)
        
            logger.debug(f"=== ANSWER BEFORE PROCESSING ===")
            logger.debug(f"Length: {len(answer)} chars")
            logger.debug(f"Preview: {answer[:200]}...")
            
            # Clean inline citations (safe - only removes citation markers)
            answer = _clean_inline_citations(answer)
            logger.debug(f"After cleaning citations: {answer[:200]}...")
            
            # Fix inline tables: Surgical fix for LLM-generated tables on single line
            # This ONLY targets inline table patterns (8+ pipes on one line)
            # Doesn't touch other content - safe and targeted
            answer = _fix_inline_tables(answer)
            logger.debug(f"After fixing inline tables: {answer[:200]}...")
            
            logger.debug(f"=== ANSWER AFTER PROCESSING ===")
            
            state["answer"] = answer.strip()
            
            # Detect if this is structured content (bulleted lists/sections)
            # BUT: Don't override visual/comparison/process/card intents - those take priority!
            original_intent = state.get("detected_intent")
            if state.get("detected_intent") not in ["visual", "comparison", "process", "card"]:
                if _detect_structured_content(answer):
                    state["detected_intent"] = "structured_content"
                    logger.info(f"  📊 Overriding intent: {original_intent} → structured_content")
                    state["trace"].append("✓ Results synthesized (structured content detected)")
                else:
                    state["trace"].append("✓ Results synthesized")
            else:
                logger.info(f"  ✅ PRESERVING INTENT: {original_intent} (not overwriting with content detection)")
                state["trace"].append(f"✓ Results synthesized (preserving {state.get('detected_intent')} intent)")
            
        except Exception as e:
            state["trace"].append(f"⚠️ Aggregation error: {str(e)}")
            # Fallback: concatenate results (no post-processing to avoid breaking markdown)
            fallback = "\n\n".join([
                f"{step['tool']}: {step['result']}"
                for step in steps
            ])
            state["answer"] = fallback.strip()  # Simple cleanup only
    
    # ===== EXTRACT SOURCES FROM TOOL MAPPING =====
    # First, check if we have detailed sources stored from rag_search
    step_sources = state.get("_step_sources", {})
    sources = []
    
    # Collect all sources from all steps
    for step_idx, srcs in step_sources.items():
        if srcs and isinstance(srcs, list):
            sources.extend(srcs)
    
    # If no detailed sources found, fall back to generic source labels
    if not sources:
        tool_sources_set = set(state.get("tool_sources", {}).values())
        
        if "rag_search" in tool_sources_set:
            sources.append({
                "source": "Uploaded Documents",
                "tool": "rag_search"
            })
        
        if "web_search" in tool_sources_set:
            sources.append({
                "source": "Web Search",
                "tool": "web_search"
            })
    
    state["sources"] = sources if sources else []
    state["candidate_source"] = "multi_step"
    
    # ===== V2: POPULATE CONTENT_DATA BY INTENT =====
    # Only build content_data if structured output didn't already set it
    if "_formatted_response" not in state:
        detected_intent = state.get("detected_intent", "markdown")
        state["content_data"] = _build_content_data_for_intent(
            answer=state.get("answer", ""),
            intent=detected_intent,
            steps=steps,
            state=state
        )
        logger.debug(f"📦 Built content_data via markdown parsing for intent: {detected_intent}")
    else:
        logger.info(f"✅ Using structured output content_data (skipping markdown parsing)")
        # Extract content_data from _formatted_response (it's a dict, not an array)
        state["content_data"] = state["_formatted_response"].get("content_data", {})
    
    # ===== V2: CONFIDENCE SCORING =====
    state["answer_confidence"] = _calculate_answer_confidence(state)
    
    logger.info(f"\n{'='*80}")
    logger.info(f"📊 AGGREGATOR RESULT")
    logger.info(f"  Intent: {detected_intent}")
    logger.info(f"  Confidence: {state['answer_confidence']:.2f}")
    logger.info(f"  Answer length: {len(state.get('answer', ''))} chars")
    logger.info(f"  Sources: {len(state.get('sources', []))}")
    logger.info(f"{'='*80}\n")
    
    return state


def _build_content_data_for_intent(answer: str, intent: str, steps: list, state: dict) -> dict:
    """
    Build structured content_data based on detected intent type.
    
    Each intent type has a specific structure for frontend rendering.
    """
    intent_lower = (intent or "markdown").lower()
    
    # CALCULATION: Extract step-by-step calculations
    if intent_lower == "calculation":
        calc_steps = []
        for step in steps:
            if step.get("tool") == "calculator":
                calc_steps.append({
                    "expression": step.get("input", ""),
                    "result": step.get("result", ""),
                    "explanation": step.get("reason", "")
                })
        
        # Extract final result from answer
        final_result = ""
        if "**Final Answer:" in answer:
            final_result = answer.split("**Final Answer:")[-1].strip()
        
        return {
            "type": "calculation",
            "data": {
                "steps": calc_steps,
                "result": final_result,
                "breakdown": answer
            }
        }
    
    # TABLE: Extract table structure
    elif intent_lower == "comparison" or intent_lower == "table":
        # Parse markdown table from answer
        table_data = _parse_markdown_table(answer)
        
        return {
            "type": "table",
            "data": {
                "headers": table_data.get("headers", []),
                "rows": table_data.get("rows", []),
                "insights": _extract_insights_from_answer(answer)
            }
        }
    
    # WEATHER: Use weather data if available
    elif intent_lower == "weather":
        weather_data = state.get("_weather_data", {})
        return {
            "type": "weather",
            "data": {
                "location": weather_data.get("location", ""),
                "current": weather_data.get("current", {}),
                "forecast": weather_data.get("forecast", []),
                "outfit_suggestion": weather_data.get("outfit_suggestion", "")
            }
        }
    
    # DEFAULT: Return as markdown
    else:
        return {
            "type": "markdown",
            "data": {"text": answer}
        }


def _parse_markdown_table(text: str) -> dict:
    """
    Parse markdown table from text.
    
    Looks for markdown table format:
    | Header 1 | Header 2 |
    |---|---|
    | Cell 1 | Cell 2 |
    """
    from loguru import logger
    
    lines = text.split("\n")
    headers = []
    rows = []
    found_separator = False
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line or "|" not in line:
            continue
            
        # Split by pipes and clean up cells
        cells = [cell.strip() for cell in line.split("|")]
        # Remove first and last if empty (from leading/trailing pipes)
        if cells and not cells[0]:
            cells = cells[1:]
        if cells and not cells[-1]:
            cells = cells[:-1]
        
        if not cells:
            continue
        
        # Check if this is a separator row (contains only dashes and pipes)
        if all(re.match(r"^-+$", cell.strip()) for cell in cells):
            found_separator = True
            logger.info(f"📊 Found table separator at line {i}")
            continue
        
        # First row with pipes before separator = headers
        if not found_separator and not headers:
            headers = cells
            logger.info(f"📊 Parsed headers: {headers}")
        # Rows after separator = data rows
        elif found_separator:
            if len(cells) == len(headers):  # Only add rows matching header count
                rows.append(cells)
                logger.info(f"📊 Parsed row {len(rows)}: {cells[:2]}...")  # Log first 2 cells
    
    logger.info(f"📊 Table parsing complete: {len(headers)} columns, {len(rows)} rows")
    
    return {
        "headers": headers,
        "rows": rows
    }


def _extract_insights_from_answer(text: str) -> str:
    """Extract insights section from answer."""
    if "## Key Insights" in text:
        return text.split("## Key Insights")[1].strip()
    elif "Key Insights" in text:
        return text.split("Key Insights")[1].strip()
    return ""


def _calculate_answer_confidence(state: dict) -> float:
    """
    Calculate answer confidence based on execution path and sources.
    
    Scoring:
    - Simple path (greeting/FAQ): 0.9-0.95
    - From documents (RAG): 0.75-0.85
    - From web search: 0.65-0.75
    - Multi-source: 0.7-0.8
    - Validation passed: +0.05
    - Validation failed: -0.15
    """
    confidence = 0.5  # Start at baseline
    
    # Boost for different execution paths
    if state.get("execution_type") == "simple":
        confidence = 0.9
    elif state.get("lightweight_detected") in ["greeting", "weather", "faq"]:
        confidence = 0.85
    
    # Boost based on sources
    sources = state.get("sources", [])
    tool_sources = state.get("tool_sources", {})
    
    if "rag_search" in tool_sources.values():
        confidence = max(confidence, 0.80)
    
    if "web_search" in tool_sources.values():
        confidence = max(confidence, 0.70)
    
    # Boost for multiple sources (cross-verification)
    unique_tools = len(set(tool_sources.values()))
    if unique_tools > 1:
        confidence = min(0.85, confidence + 0.05)
    
    # Validation status
    if state.get("validated") is True:
        confidence = min(1.0, confidence + 0.05)
    elif state.get("validated") is False:
        confidence = max(0.0, confidence - 0.15)
    
    # Cap between 0 and 1
    return min(1.0, max(0.0, confidence))
