"""
Streaming Event Types and Utilities

Defines Server-Sent Events (SSE) for real-time progress streaming.
"""

from enum import Enum
from datetime import datetime
import json
from typing import Dict, Any, List, Optional


class StreamEventType(str, Enum):
    """All possible streaming event types"""
    # Initialization
    QUERY_RECEIVED = "query_received"
    
    # Detector phase
    DETECTOR_START = "detector_start"
    DETECTOR_COMPLETE = "detector_complete"
    
    # Planner phase (complex queries only)
    PLANNER_START = "planner_start"
    PLANNER_COMPLETE = "planner_complete"
    
    # Executor phase
    EXECUTOR_START = "executor_start"
    EXECUTOR_STEP_START = "executor_step_start"
    EXECUTOR_STEP_COMPLETE = "executor_step_complete"
    EXECUTOR_COMPLETE = "executor_complete"
    
    # Aggregator phase
    AGGREGATOR_START = "aggregator_start"
    AGGREGATOR_PROGRESS = "aggregator_progress"
    AGGREGATOR_COMPLETE = "aggregator_complete"
    
    # Validator phase
    VALIDATOR_START = "validator_start"
    VALIDATOR_COMPLETE = "validator_complete"
    
    # Completion
    RESPONSE_COMPLETE = "response_complete"
    
    # Error handling
    ERROR = "error"


class StreamEvent:
    """SSE-compliant streaming event"""
    
    def __init__(self, event_type: StreamEventType, data: Dict[str, Any]):
        self.type = event_type.value
        self.timestamp = datetime.now().isoformat()
        self.data = data
    
    def to_sse(self) -> str:
        """Convert to Server-Sent Events format (data: JSON\n\n)"""
        event_payload = {
            "type": self.type,
            "timestamp": self.timestamp,
            "data": self.data
        }
        return f"data: {json.dumps(event_payload)}\n\n"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "type": self.type,
            "timestamp": self.timestamp,
            "data": self.data
        }


def create_event(
    event_type: StreamEventType, 
    data: Dict[str, Any],
    query_id: Optional[str] = None
) -> StreamEvent:
    """
    Helper to create a streaming event.
    
    Args:
        event_type: Type of event from StreamEventType enum
        data: Event payload data
        query_id: Optional query identifier (added to data if provided)
    
    Returns:
        StreamEvent object that can be serialized or formatted as SSE
    """
    if query_id:
        data["query_id"] = query_id
    return StreamEvent(event_type, data)


# ===== EVENT PAYLOADS (for reference) =====

class QueryReceivedEvent:
    """Event when query is received"""
    @staticmethod
    def payload(query: str, query_id: str) -> Dict[str, Any]:
        return {
            "query": query,
            "query_id": query_id,
            "received_at": datetime.now().isoformat()
        }


class DetectorEvent:
    """Event when detector completes"""
    @staticmethod
    def payload(
        execution_type: str,
        detected_intent: str,
        answer: Optional[str] = None,
        content_data: Optional[Dict] = None,
        duration_ms: int = 0
    ) -> Dict[str, Any]:
        payload = {
            "execution_type": execution_type,
            "detected_intent": detected_intent,
            "duration_ms": duration_ms
        }
        if answer:
            payload["answer"] = answer
        if content_data:
            payload["content_data"] = content_data
        return payload


class PlannerEvent:
    """Event when planner creates plan"""
    @staticmethod
    def payload(
        steps: List[Dict[str, Any]],
        duration_ms: int = 0,
        query_complexity: Optional[str] = None
    ) -> Dict[str, Any]:
        return {
            "steps": steps,
            "step_count": len(steps),
            "query_complexity": query_complexity,
            "duration_ms": duration_ms
        }


class ExecutorStepEvent:
    """Event when executor completes a step"""
    @staticmethod
    def start_payload(
        step_number: int,
        total_steps: int,
        tool: str,
        description: str
    ) -> Dict[str, Any]:
        return {
            "step_number": step_number,
            "total_steps": total_steps,
            "tool": tool,
            "description": description
        }
    
    @staticmethod
    def complete_payload(
        step_number: int,
        result_preview: str,
        result_type: str,
        duration_ms: int = 0,
        sources: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        payload = {
            "step_number": step_number,
            "result_preview": result_preview,
            "result_type": result_type,
            "duration_ms": duration_ms
        }
        if sources:
            payload["sources"] = sources
        return payload


class AggregatorEvent:
    """Event when aggregator generates answer"""
    @staticmethod
    def progress_payload(
        partial_answer_md: str,
        completion_percentage: int = 0,
        detected_intent: Optional[str] = None
    ) -> Dict[str, Any]:
        return {
            "partial_answer_md": partial_answer_md,
            "completion_percentage": completion_percentage,
            "detected_intent": detected_intent
        }
    
    @staticmethod
    def complete_payload(
        answer: str,
        detected_intent: str,
        content_data: Dict[str, Any],
        sources: List[Dict],
        duration_ms: int = 0
    ) -> Dict[str, Any]:
        return {
            "answer": answer,
            "detected_intent": detected_intent,
            "content_data": content_data,
            "sources": sources,
            "duration_ms": duration_ms
        }


class ValidatorEvent:
    """Event when validator completes"""
    @staticmethod
    def payload(
        validated: bool,
        confidence: float,
        reasoning: str = "",
        duration_ms: int = 0
    ) -> Dict[str, Any]:
        return {
            "validated": validated,
            "confidence": confidence,
            "reasoning": reasoning,
            "duration_ms": duration_ms
        }


class ResponseCompleteEvent:
    """Event when response is fully complete"""
    @staticmethod
    def payload(
        total_duration_ms: int,
        confidence: float,
        steps_executed: int = 0,
        query_id: Optional[str] = None
    ) -> Dict[str, Any]:
        payload = {
            "total_duration_ms": total_duration_ms,
            "confidence": confidence,
            "steps_executed": steps_executed
        }
        if query_id:
            payload["query_id"] = query_id
        return payload


class ErrorEvent:
    """Event when error occurs"""
    @staticmethod
    def payload(
        message: str,
        error_type: str,
        error_details: Optional[str] = None
    ) -> Dict[str, Any]:
        payload = {
            "message": message,
            "error_type": error_type
        }
        if error_details:
            payload["error_details"] = error_details
        return payload


# ===== STREAMING STATE MANAGER =====

class StreamingStateManager:
    """
    Manages streaming state for a single query.
    Collects events and provides query-level tracking.
    """
    
    def __init__(self, query_id: str):
        self.query_id = query_id
        self.events: List[StreamEvent] = []
        self.start_time = datetime.now()
    
    def add_event(self, event_type: StreamEventType, data: Dict[str, Any]) -> StreamEvent:
        """Add an event to the stream"""
        event = StreamEvent(event_type, data)
        self.events.append(event)
        return event
    
    def get_elapsed_ms(self) -> int:
        """Get elapsed time since start in milliseconds"""
        delta = datetime.now() - self.start_time
        return int(delta.total_seconds() * 1000)
    
    def get_all_events(self) -> List[Dict[str, Any]]:
        """Get all events as dictionaries"""
        return [event.to_dict() for event in self.events]
    
    def get_events_sse(self) -> str:
        """Get all events formatted as SSE stream"""
        return "".join(event.to_sse() for event in self.events)
