NO_ANSWER_PATTERNS = [
    "insufficient information",
    "not found in the provided documents",
    "does not contain information",
    "cannot be determined from the context",
    "i don't know",
]

def is_supported_answer(answer: str) -> bool:
    answer_lower = answer.lower()
    return not any(p in answer_lower for p in NO_ANSWER_PATTERNS)
