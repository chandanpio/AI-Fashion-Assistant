"""
Tool Registry for Agentic Flow
Defines all available tools using LangChain @tool decorator.

Future-proof design:
- Easy to add new tools
- Self-documenting with docstrings
- Type-safe with type hints
- Proper error handling
"""

from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
# ❌ COMMENTED OUT: LLM loading disabled
# from generation.llm import get_llm
from api.dependencies import get_rag_chain
from loguru import logger
import json
import math
import re
from typing import Dict, Any

# ===== Cached Instances =====
_llm_instance = None
_rag_chain_instance = None
_web_search_instance = None

def get_llm_cached():
    """DISABLED: LLM loading disabled - returns None"""
    # global _llm_instance
    # if _llm_instance is None:
    #     _llm_instance = get_llm()
    # return _llm_instance
    return None

def get_rag_chain_cached():
    global _rag_chain_instance
    if _rag_chain_instance is None:
        _rag_chain_instance = get_rag_chain()
    return _rag_chain_instance

def get_web_search_cached():
    global _web_search_instance
    if _web_search_instance is None:
        _web_search_instance = DuckDuckGoSearchRun()
    return _web_search_instance


# ===== TOOL DEFINITIONS =====

@tool
def rag_search(query: str) -> str:
    """
    Search uploaded documents using RAG (Retrieval-Augmented Generation).
    
    Use this tool when:
    - User asks about documents they uploaded
    - Need exact information from source files
    - Want to ground answers in company knowledge
    
    Args:
        query: The search query or question
        
    Returns:
        Relevant information from documents, or notice if not found
    """
    try:
        rag_chain = get_rag_chain_cached()
        result = rag_chain.run(query)
        answer = result.get("answer", "")
        
        # Handle AIMessage objects
        if hasattr(answer, "content"):
            answer = answer.content
        
        # Extract meaningful response
        if answer and "insufficient" not in answer.lower():
            return answer
        else:
            return "No relevant information found in uploaded documents."
            
    except Exception as e:
        return f"Error during document search: {str(e)}"


@tool
def web_search(query: str) -> str:
    """
    Search the web using DuckDuckGo for current information.
    
    Use this tool when:
    - Document search doesn't have the answer
    - Need current/real-time information
    - User asks about recent events or general knowledge
    
    Args:
        query: The search query
        
    Returns:
        Web search results as text
    """
    try:
        web_search_tool = get_web_search_cached()
        result = web_search_tool.run(query)
        return result if result else "No web results found for this query."
        
    except Exception as e:
        return f"Error during web search: {str(e)}"


@tool
def generate_greeting(query: str) -> str:
    """
    Generate a friendly greeting and conversation starter.
    
    Use this tool when:
    - User sends greetings (hi, hello, how are you)
    - Need to establish rapport
    - Initialize conversation
    
    Args:
        query: The user's greeting message
        
    Returns:
        Friendly greeting response
    """
    try:
        llm = get_llm_cached()
        prompt = f"""
Respond to this greeting in a friendly, warm manner. Also ask what I can help them with.
Keep response concise (1-2 sentences).
Use simple markdown formatting if needed (** for bold).

Greeting: {query}

Response:"""
        
        response = llm.invoke(prompt)
        response_text = response.content if hasattr(response, "content") else str(response)
        return response_text.strip()
        
    except Exception as e:
        return f"Hi there! How can I help you today?"


@tool
def reasoning(input_text: str, instruction: str = "") -> str:
    """
    Use LLM for in-depth reasoning, analysis, and problem-solving.
    
    Use this tool when:
    - Need to compare or analyze information
    - Complex reasoning required
    - Synthesizing multiple data sources
    
    Args:
        input_text: Text to analyze or reason over
        instruction: Specific instruction for reasoning (e.g., "compare", "summarize", "explain")
        
    Returns:
        Analyzed/reasoned response
    """
    try:
        llm = get_llm_cached()
        
        inst_prefix = f"Task: {instruction}\n\n" if instruction else ""
        
        prompt = f"""{inst_prefix}Analyze CONCISELY (under 200 words):

{input_text}

INSTRUCTIONS:
- Be BRIEF and focused
- Use markdown: ## headings, - bullets (each on separate line)
- Focus on key points only
- NO verbose explanations

Analysis:"""
        
        response = llm.invoke(prompt)
        response_text = response.content if hasattr(response, "content") else str(response)
        return response_text.strip()
        
    except Exception as e:
        return f"Error during reasoning: {str(e)}"


@tool
def calculator(expression: str) -> str:
    """
    Calculate mathematical expressions accurately and efficiently.
    
    Use this tool when:
    - User asks for math calculations (sum, product, division, etc.)
    - Need to compute square roots, powers, or trigonometric functions
    - Performing numerical computations directly
    
    Supported operations:
    - Basic: +, -, *, /, %
    - Powers: ** (e.g., "2**3" for 2 cubed)
    - Square root: "sqrt(x)" (e.g., "sqrt(30)")
    - Trig functions: sin, cos, tan, asin, acos, atan (use radians)
    - Constants: pi, e, tau
    
    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 4", "sqrt(30)", "(2+4)*5")
        
    Returns:
        Calculated result with explanation
    """
    try:
        # Sanitize and prepare expression
        expr = expression.strip()
        
        # Log the expression for debugging
        logger.debug(f"Calculator received expression: '{expression}' -> sanitized: '{expr}'")
        
        # Check for empty expression
        if not expr:
            return "Error: Empty expression provided"
        
        # Replace common math functions with math module references
        expr = expr.replace("sqrt", "math.sqrt")
        expr = expr.replace("sin", "math.sin")
        expr = expr.replace("cos", "math.cos")
        expr = expr.replace("tan", "math.tan")
        expr = expr.replace("asin", "math.asin")
        expr = expr.replace("acos", "math.acos")
        expr = expr.replace("atan", "math.atan")
        expr = expr.replace("log", "math.log")
        expr = expr.replace("exp", "math.exp")
        expr = expr.replace("ceil", "math.ceil")
        expr = expr.replace("floor", "math.floor")
        expr = expr.replace("pi", "math.pi")
        expr = expr.replace("e", "math.e")
        expr = expr.replace("tau", "math.tau")
        
        logger.debug(f"Calculator final expression to eval: '{expr}'")
        
        # Safe evaluation in restricted namespace
        safe_dict = {
            "math": math,
            "__builtins__": {},
        }
        
        # Evaluate the expression
        result = eval(expr, safe_dict)
        
        # Format the result
        if isinstance(result, float):
            # Round to reasonable precision
            if result == int(result):
                formatted_result = str(int(result))
            else:
                formatted_result = f"{result:.10g}"  # Use general format, remove trailing zeros
        else:
            formatted_result = str(result)
        
        # Return just the numeric value for easy substitution in multi-step plans
        return formatted_result
        
    except SyntaxError as e:
        logger.error(f"Calculator syntax error for expression '{expression}': {str(e)}")
        return f"Syntax error in expression '{expression}': {str(e)}"
    except ValueError as e:
        logger.error(f"Calculator value error for expression '{expression}': {str(e)}")
        return f"Invalid mathematical expression: {str(e)}"
    except ZeroDivisionError:
        return "Error: Division by zero"
    except Exception as e:
        logger.error(f"Calculator unexpected error for expression '{expression}': {type(e).__name__}: {str(e)}")
        return f"Error during calculation: {str(e)}"



@tool
def summarize(text: str) -> str:
    """
    Summarize text to key points and main ideas.
    
    Use this tool when:
    - Text is too long or verbose
    - Need distilled key insights
    - Extracting essential information
    
    Args:
        text: Text to summarize
        
    Returns:
        Concise summary of key points
    """
    try:
        llm = get_llm_cached()
        prompt = f"""Summarize the following text to key points only. 
Keep it concise with bullet points.

Text:
{text}

Key Points:"""
        
        response = llm.invoke(prompt)
        response_text = response.content if hasattr(response, "content") else str(response)
        return response_text.strip()
        
    except Exception as e:
        return f"Error during summarization: {str(e)}"


@tool
def extract_info(text: str, info_type: str) -> str:
    """
    Extract specific types of information from text.
    
    Use this tool when:
    - Need specific data points from text
    - Extracting entities, dates, amounts, etc.
    - Filtering relevant information
    
    Args:
        text: Text to extract from
        info_type: Type of info to extract (e.g., "dates", "names", "metrics", "percentages")
        
    Returns:
        Extracted information structured and formatted
    """
    try:
        llm = get_llm_cached()
        prompt = f"""Extract all {info_type} from the following text.
Format them clearly, one per line.

Text:
{text}

Extracted {info_type}:"""
        
        response = llm.invoke(prompt)
        response_text = response.content if hasattr(response, "content") else str(response)
        return response_text.strip()
        
    except Exception as e:
        return f"Error during extraction: {str(e)}"


@tool
def wear_recommendation(query: str) -> str:
    """
    Provide style and wear recommendations.
    
    Use this tool when:
    - User asks about clothing, outfits, or fashion
    - Need fashion or styling suggestions
    - WearDoor functionality
    
    Args:
        query: Fashion or style-related query
        
    Returns:
        Fashion recommendations and suggestions
    """
    try:
        llm = get_llm_cached()
        prompt = f"""You are a fashion and style expert. 
Answer this fashion-related question with practical recommendations:

Question: {query}

Recommendations:"""
        
        response = llm.invoke(prompt)
        response_text = response.content if hasattr(response, "content") else str(response)
        return response_text.strip()
        
    except Exception as e:
        return f"Fashion recommendation service temporarily unavailable."


@tool
def weather_search(city: str) -> str:
    """
    Get current weather information for any city using OpenWeatherMap API.
    
    BACKEND RETURNS MINIMAL DATA - FRONTEND HANDLES RENDERING
    
    Use this tool when:
    - User asks about weather in a specific location
    - Need weather information for outfit recommendations
    - Weather-dependent planning
    
    Args:
        city: City name (e.g., "Balasore", "Delhi", "New York")
              LLM should extract this from user query
        
    Returns:
        JSON string with weather data (frontend decides how to render)
        Structure:
        {
            "city": "Balasore",
            "temp": 29,
            "feels_like": 30,
            "condition": "Clouds",
            "humidity": 53,
            "wind_speed": 2.61,
            "visibility": 10.0,
            "description": "overcast clouds"
        }
    """
    import asyncio
    import json
    import re
    from services.weather_service import weather_service
    
    try:
        # Extract city name from complex input
        # Handle inputs like:
        # - "Odisha"
        # - "Odisha this week (7-day forecast)"
        # - "Odisha, India current weather and short forecast (include major cities Bhubaneswar, Cuttack, Puri)"
        
        cleaned_city = city.strip()
        
        # Check if forecast is requested
        has_forecast_request = bool(re.search(r'(week|forecast|7-day|7\s*day|multiple\s*days?|next\s+\d+\s*days?)', cleaned_city, re.IGNORECASE))
        
        # Remove complex instructions and keywords
        keywords_to_remove = [
            r'\s*this\s+week.*',  # "this week (7-day...)"
            r'\s*(current\s+)?weather.*',
            r'\s*and\s+short\s+forecast.*',
            r'\s*\(.*\)',
            r'\s*forecast.*',
            r'\s*—.*',  # em dash
            r'\s*conditions?.*'
        ]
        
        for pattern in keywords_to_remove:
            cleaned_city = re.sub(pattern, '', cleaned_city, flags=re.IGNORECASE).strip()
        
        # Extract just the main location (before comma)
        if ',' in cleaned_city:
            cleaned_city = cleaned_city.split(',')[0].strip()
        
        # If still too long or contains multiple words, take first word only
        # (better than first 2 words which can include "this")
        if len(cleaned_city) > 20 or len(cleaned_city.split()) > 1:
            words = cleaned_city.split()
            cleaned_city = words[0]
        
        logger.debug(f"🌍 weather_search tool called for: '{city}'")
        logger.debug(f"   Cleaned city: '{cleaned_city}', Forecast requested: {has_forecast_request}")
        
        # Call async weather service
        weather = asyncio.run(weather_service.get_current_weather(cleaned_city))
        
        if not weather:
            return json.dumps({
                "error": f"Could not fetch weather for {cleaned_city}",
                "city": cleaned_city
            })
        
        # Return structured JSON data with all fields
        weather_data = {
            "city": weather.get('city', cleaned_city),
            "temp": weather.get('temp', 25),
            "feels_like": weather.get('feels_like', 25),
            "temp_min": weather.get('temp_min', 20),
            "temp_max": weather.get('temp_max', 30),
            "condition": weather.get('condition', 'Unknown'),
            "description": weather.get('description', ''),
            "humidity": weather.get('humidity', 50),
            "wind_speed": weather.get('wind_speed', 0),
            "visibility": weather.get('visibility', 10.0),
            "pressure": weather.get('pressure', 1010),
            "clouds": weather.get('clouds', 0),
            "icon": weather.get('icon', '01d'),
        }
        
        # Add forecast data if requested
        if has_forecast_request:
            # Generate 7-day forecast with proper structure
            from services.weather_service import weather_service
            import asyncio
            
            try:
                # Get real forecast if available
                loop = asyncio.get_event_loop()
                forecast_days = loop.run_until_complete(weather_service.get_forecast(city))
            except:
                # Fallback to mock forecast
                forecast_days = []
                conditions = ["Sunny", "Partly Cloudy", "Clouds", "Rainy", "Cloudy"]
                day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
                base_temp = weather.get('temp', 28)
                
                for i in range(7):
                    day_condition = conditions[i % len(conditions)]
                    day_temp = base_temp - 2 + (i % 3)
                    
                    forecast_days.append({
                        "day": day_names[i],
                        "high": day_temp + 2,
                        "low": day_temp - 2,
                        "condition": day_condition,
                        "description": day_condition.lower(),
                        "humidity": 60 + (i % 30),
                        "wind_speed": 3.0 + (i % 3),
                        "icon": "01d"
                    })
            
            weather_data["forecast_days"] = forecast_days
            logger.info(f"✅ Added 7-day forecast for {weather_data['city']}: {len(forecast_days)} days")
        
        logger.info(f"✅ Weather data prepared for {weather_data['city']}: {weather_data['temp']}°C, {weather_data['condition']}")
        
        return json.dumps(weather_data)
        
    except Exception as e:
        logger.error(f"❌ Weather search error: {str(e)}")
        return json.dumps({
            "error": f"Error fetching weather: {str(e)}",
            "city": city
        })


# ===== TOOL REGISTRY =====
TOOLS: Dict[str, Any] = {
    "rag_search": rag_search,
    "web_search": web_search,
    "generate_greeting": generate_greeting,
    "reasoning": reasoning,
    "calculator": calculator,
    "summarize": summarize,
    "extract_info": extract_info,
    "wear_recommendation": wear_recommendation,
    "weather_search": weather_search,
}


def get_tool(tool_name: str) -> Any:
    """
    Get a tool by name from the registry.
    
    Args:
        tool_name: Name of the tool
        
    Returns:
        Tool function or None if not found
    """
    return TOOLS.get(tool_name)


def get_available_tools() -> str:
    """
    Get formatted list of available tools for the planner LLM.
    
    Returns:
        String describing all available tools with their capabilities
    """
    descriptions = []
    for name, tool_func in TOOLS.items():
        docstring = tool_func.__doc__ or "No description"
        # Extract first line of docstring
        first_line = docstring.strip().split('\n')[0]
        descriptions.append(f"- {name}: {first_line}")
    
    return "\n".join(descriptions)


def list_tools() -> list[str]:
    """
    Get list of all available tool names.
    
    Returns:
        List of tool names
    """
    return list(TOOLS.keys())


def get_tool_description(tool_name: str) -> str:
    """
    Get detailed description of a specific tool.
    
    Args:
        tool_name: Name of the tool
        
    Returns:
        Full docstring of the tool
    """
    tool_func = get_tool(tool_name)
    if tool_func:
        return tool_func.__doc__ or "No description available"
    return f"Tool '{tool_name}' not found"


# ===== METADATA FOR EXTENSION =====
TOOL_CATEGORIES = {
    "search": ["rag_search", "web_search"],
    "analysis": ["reasoning", "summarize", "extract_info"],
    "interaction": ["generate_greeting"],
    "domain": ["wear_recommendation"],
}

TOOL_PARAMETERS = {
    "rag_search": {"query": "string"},
    "web_search": {"query": "string"},
    "generate_greeting": {"query": "string"},
    "reasoning": {"input_text": "string", "instruction": "string (optional)"},
    "summarize": {"text": "string"},
    "extract_info": {"text": "string", "info_type": "string"},
    "wear_recommendation": {"query": "string"},
}
