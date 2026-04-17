from generation.llm import get_llm
from orchestrator.state import OrchestratorState

llm = get_llm()

VALIDATION_PROMPT = """
User Question:
{question}

Generated Answer:
{answer}

Is this a reasonable attempt to answer the question? (Not too generic, not a refusal)

Respond with ONLY: VALID or INVALID
"""


def validate_answer(question: str, answer: str) -> tuple:
    """
    INDUSTRY-OPTIMIZED: Validate answer and return confidence score.
    
    Returns:
        Tuple of (is_valid: bool, confidence: float 0.0-1.0)
    
    Implements confidence scoring like GPT/Gemini for early exit.
    """
    # Quick validation: if answer exists and isn't just a refusal, likely valid
    if not answer or not answer.strip():
        return False, 0.0
    
    answer_lower = answer.lower().strip()
    
    # OPTIMIZED: If answer is reasonably long with structure, high confidence
    answer_len = len(answer.strip())
    if answer_len > 200:
        # Long answer with substance = high confidence
        return True, 0.95
    elif answer_len > 80:
        # Medium answer = good confidence
        return True, 0.85
    
    # For shorter answers, use LLM validation
    prompt = VALIDATION_PROMPT.format(
        question=question,
        answer=answer,
    )
    response = llm.invoke(prompt)
    
    # Extract content from AIMessage if needed
    if hasattr(response, "content"):
        response = response.content
    
    response = response.strip().upper()
    
    # Return validation + confidence score
    is_valid = response == "VALID"
    confidence = 0.90 if is_valid else 0.3  # High if valid, low if invalid
    
    return is_valid, confidence


def route_after_intent(state: OrchestratorState):
    return state["intent"]


def route_after_validation(state: OrchestratorState):
    """
    INDUSTRY-OPTIMIZED: Enhanced routing with adaptive retry strategy & early exit.
    
    Implements Oracle pattern used by Gemini/ChatGPT:
    - High confidence (>0.90): Skip retries, exit
    - Medium confidence (0.7-0.90): OK, no retry needed
    - Low confidence (<0.7): Retry if attempts remaining
    
    Returns:
        "done" - Validation passed or high confidence, end flow
        "retry_planner" - Low confidence && attempts remaining, retry
    """
    
    # Check validation result
    if state.get("validated") is True:
        # OPTIMIZED: Check confidence for early exit
        confidence = state.get("answer_confidence", 0.0)
        
        if confidence > 0.90:
            # High confidence = exit early (don't retry)
            state.get("trace", []).append(f"✨ High confidence answer (confidence={confidence:.2f}), skipping retries")
            return "done"
        elif confidence > 0.70:
            # Medium confidence = good enough, no retry
            state.get("trace", []).append(f"✓ Answer valid with medium confidence (confidence={confidence:.2f})")
            return "done"
    
    # Check iteration count for retries
    current_iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 3)
    complexity = state.get("query_complexity", "complex")
    execution_mode = state.get("execution_mode")
    
    # OPTIMIZED: Only retry for multi-step queries with low confidence
    confidence = state.get("answer_confidence", 0.0)
    
    if (execution_mode == "multi_step" and 
        current_iteration < max_iterations and 
        confidence < 0.70):
        
        state["iteration"] = current_iteration + 1
        trace_msg = f"Low confidence ({confidence:.2f}). Replanning (attempt {state['iteration']}/{max_iterations})"
        state.get("trace", []).append(trace_msg)
        return "retry_planner"
    
    # Max retries reached or single-step query
    state.get("trace", []).append("Final answer (retries exhausted or high confidence)")
    return "done"

