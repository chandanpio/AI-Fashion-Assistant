"""
Detector Node - Query classification and simple path handling.

Routes queries to simple or complex execution paths based on pattern detection.
For simple queries (greetings, FAQs, weather), generates answer directly.
For complex queries, just classifies and passes to planner.
"""

from orchestrator.state import OrchestratorState
from loguru import logger
from datetime import datetime
from typing import Optional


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


def _handle_weather_simple(query: str, state: OrchestratorState) -> Optional[str]:
    """Handle simple weather queries."""
    try:
        from services.weather_service import weather_service
        
        # Extract location if mentioned
        location = "current"  # Default to user's current location
        
        if any(place in query.lower() for place in ["new york", "ny", "london", "tokyo", "paris", "la", "los angeles"]):
            # Simple hardcoded locations for demo
            location = query.lower()
            for place in ["new york", "london", "tokyo", "paris", "la", "los angeles"]:
                if place in location:
                    location = place.title()
                    break
        
        # Get weather - using mock data for now (weather_service.get_current_weather is async)
        weather_data = weather_service._get_mock_weather(location)
        
        if weather_data:
            state["_weather_data"] = weather_data
            
            # Extract fields from weather_data (not nested under "current")
            temp = weather_data.get("temp", "N/A")
            condition = weather_data.get("condition", "N/A")
            humidity = weather_data.get("humidity", "N/A")
            wind_speed = weather_data.get("wind_speed", "N/A")
            description = weather_data.get("description", "N/A")
            
            # Build markdown answer
            answer = f"""**{location}**
            
Current Conditions:
- Temperature: {temp}°C
- Condition: {condition}
- Description: {description}
- Humidity: {humidity}%
- Wind Speed: {wind_speed} m/s

"""
            # Add outfit suggestion based on temperature
            outfit = weather_service.get_outfit_suggestion(int(temp), condition) if isinstance(temp, int) else ""
            if outfit:
                answer += f"\n**Outfit Suggestion**: {outfit}"
            
            return answer.strip()
    except Exception as e:
        logger.error(f"Weather service error: {str(e)}")
    
    return None
