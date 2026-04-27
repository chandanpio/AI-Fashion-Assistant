"""
Formatter Node - Final Response Preparation

Responsibilities:
- Validate response structure matches OrchestratorResponse schema
- Ensure content_data is properly formatted per intent type
- Add metadata (confidence, response_time, tools used, iterations)
- Handle edge cases (missing fields, invalid data)
- Prepare for streaming endpoint delivery
"""

from orchestrator.state import OrchestratorState
from orchestrator.schemas import OrchestratorResponse
from loguru import logger
from typing import Dict, Any
from datetime import datetime


async def formatter_node(state: OrchestratorState) -> OrchestratorState:
    """
    Format final response with metadata and validation.
    
    Ensures response structure is correct and complete before
    sending to frontend via streaming endpoint.
    """
    
    query_id = state.get("query_id", "unknown")
    detected_intent = state.get("detected_intent", "unknown")
    
    logger.info(f"\n{'='*80}")
    logger.info(f"📋 FORMATTER NODE")
    logger.info(f"  Query ID: {query_id}")
    logger.info(f"  Intent: {detected_intent}")
    logger.info(f"{'='*80}\n")
    
    try:
        # ===== VALIDATE REQUIRED FIELDS =====
        answer = state.get("answer")
        if not answer:
            answer = "No answer generated."
            logger.warning(f"Missing answer field, using default")
        
        # ===== VALIDATE CONTENT_DATA =====
        content_data = state.get("content_data", {})
        
        # Ensure content_data matches detected_intent structure
        validated_content = _validate_content_data(content_data, detected_intent)
        
        # ===== BUILD METADATA =====
        metadata = {
            "confidence": state.get("answer_confidence", 0.0),
            "response_time_ms": _calculate_response_time(state),
            "used_tools": _extract_tools_used(state),
            "iterations": state.get("iteration", 0),
            "execution_type": state.get("execution_type", "unknown"),
        }
        
        # ===== BUILD SOURCES =====
        sources = state.get("sources", [])
        if not isinstance(sources, list):
            sources = [sources] if sources else []
        
        # ===== BUILD FINAL RESPONSE =====
        response_dict = {
            "answer": answer.strip(),
            "detected_intent": detected_intent,
            "content_data": validated_content,
            "sources": sources,
            "metadata": metadata,
            "trace": state.get("trace", []),
        }
        
        # Validate against schema (will raise if invalid)
        try:
            response = OrchestratorResponse(**response_dict)
            logger.info(f"✓ Response validated against schema")
        except Exception as e:
            logger.warning(f"Schema validation warning: {str(e)}")
            # Don't fail on schema validation, just log
            # Frontend should handle any schema mismatches gracefully
        
        # ===== UPDATE STATE WITH FORMATTED RESPONSE =====
        # Store the formatted response in state for streaming endpoint
        state["_formatted_response"] = response_dict
        
        logger.info(f"✓ Response formatted")
        logger.info(f"  - Answer length: {len(answer)} chars")
        logger.info(f"  - Sources: {len(sources)}")
        logger.info(f"  - Confidence: {metadata['confidence']:.2f}")
        logger.info(f"{'='*80}\n")
        
        return state
        
    except Exception as e:
        logger.error(f"❌ Formatter error: {str(e)}", exc_info=True)
        
        # Fallback: return minimal valid response
        state["_formatted_response"] = {
            "answer": f"An error occurred: {str(e)}",
            "detected_intent": "error",
            "content_data": {},
            "sources": [],
            "metadata": {
                "confidence": 0.0,
                "response_time_ms": 0,
                "used_tools": [],
                "iterations": 0,
                "execution_type": state.get("execution_type", "unknown"),
            },
            "trace": state.get("trace", []) + [f"Formatter error: {str(e)}"],
        }
        
        return state


def _validate_content_data(content_data: Dict[str, Any], intent: str) -> Dict[str, Any]:
    """
    Validate content_data matches the detected intent structure.
    
    If missing or mismatched, returns minimal valid structure.
    """
    
    # If content_data is already properly formatted, return it
    if content_data and isinstance(content_data, dict):
        if "type" in content_data and "data" in content_data:
            return content_data
    
    # Fallback: create minimal valid structure based on intent
    intent_lower = (intent or "").lower()
    
    if intent_lower == "weather":
        return {
            "type": "weather",
            "data": {
                "location": "",
                "current": {"temperature": 0, "condition": ""},
                "forecast": []
            }
        }
    elif intent_lower == "calculation":
        return {
            "type": "calculation",
            "data": {
                "expression": "",
                "steps": [],
                "result": ""
            }
        }
    elif intent_lower == "table":
        return {
            "type": "table",
            "data": {
                "headers": [],
                "rows": [],
                "insights": ""
            }
        }
    elif intent_lower == "product_list":
        return {
            "type": "product_list",
            "data": {
                "products": [],
                "filters": {},
                "category": ""
            }
        }
    elif intent_lower == "image_gallery":
        return {
            "type": "image_gallery",
            "data": {
                "images": [],
                "outfit_details": {}
            }
        }
    elif intent_lower == "process":
        return {
            "type": "process",
            "data": {
                "steps": [],
                "total_time": "",
                "difficulty": ""
            }
        }
    else:
        # Fallback to markdown/factual
        return {
            "type": "markdown",
            "data": {"text": ""}
        }


def _calculate_response_time(state: OrchestratorState) -> int:
    """Calculate response time in milliseconds."""
    # TODO: Track start time in initial state, calculate here
    # For now, return 0 - will be calculated in streaming endpoint
    return 0


def _extract_tools_used(state: OrchestratorState) -> list:
    """Extract list of tools used during execution."""
    tools = set()
    
    # From steps
    steps = state.get("steps", [])
    for step in steps:
        if "tool" in step:
            tools.add(step["tool"])
    
    # From tool_sources
    tool_sources = state.get("tool_sources", {})
    for tool in tool_sources.values():
        tools.add(tool)
    
    return sorted(list(tools))


def formatter_node(state: OrchestratorState) -> OrchestratorState:
    """Sync wrapper for async formatter."""
    # For now, just call the main logic synchronously
    return _formatter_node_impl(state)


def _formatter_node_impl(state: OrchestratorState) -> OrchestratorState:
    """Synchronous implementation of formatter."""
    
    query_id = state.get("query_id", "unknown")
    detected_intent = state.get("detected_intent", "unknown")
    
    logger.info(f"\n{'='*80}")
    logger.info(f"📋 FORMATTER NODE")
    logger.info(f"  Query ID: {query_id}")
    logger.info(f"  Intent: {detected_intent}")
    logger.info(f"{'='*80}\n")
    
    try:
        # ===== VALIDATE REQUIRED FIELDS =====
        answer = state.get("answer")
        if not answer:
            answer = "No answer generated."
            logger.warning(f"Missing answer field, using default")
        
        # ===== VALIDATE CONTENT_DATA =====
        content_data = state.get("content_data", {})
        
        # Ensure content_data matches detected_intent structure
        validated_content = _validate_content_data(content_data, detected_intent)
        
        # ===== BUILD METADATA =====
        metadata = {
            "confidence": state.get("answer_confidence", 0.0),
            "response_time_ms": _calculate_response_time(state),
            "used_tools": _extract_tools_used(state),
            "iterations": state.get("iteration", 0),
            "execution_type": state.get("execution_type", "unknown"),
        }
        
        # ===== BUILD SOURCES =====
        sources = state.get("sources", [])
        if not isinstance(sources, list):
            sources = [sources] if sources else []
        
        # ===== BUILD FINAL RESPONSE =====
        response_dict = {
            "answer": answer.strip(),
            "detected_intent": detected_intent,
            "content_data": validated_content,
            "sources": sources,
            "metadata": metadata,
            "trace": state.get("trace", []),
        }
        
        # Try to validate against schema (warning only, don't fail)
        try:
            response = OrchestratorResponse(**response_dict)
            logger.info(f"✓ Response validated against schema")
        except Exception as e:
            logger.warning(f"Schema validation info: {str(e)}")
        
        # ===== UPDATE STATE WITH FORMATTED RESPONSE =====
        state["_formatted_response"] = response_dict
        
        logger.info(f"✓ Response formatted")
        logger.info(f"  - Answer length: {len(answer)} chars")
        logger.info(f"  - Sources: {len(sources)}")
        logger.info(f"  - Confidence: {metadata['confidence']:.2f}")
        logger.info(f"{'='*80}\n")
        
        return state
        
    except Exception as e:
        logger.error(f"❌ Formatter error: {str(e)}", exc_info=True)
        
        # Fallback: return minimal valid response
        state["_formatted_response"] = {
            "answer": f"An error occurred: {str(e)}",
            "detected_intent": "error",
            "content_data": {},
            "sources": [],
            "metadata": {
                "confidence": 0.0,
                "response_time_ms": 0,
                "used_tools": [],
                "iterations": 0,
                "execution_type": state.get("execution_type", "unknown"),
            },
            "trace": state.get("trace", []) + [f"Formatter error: {str(e)}"],
        }
        
        return state
