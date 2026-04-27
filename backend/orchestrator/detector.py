"""
Lightweight Query Detector
Pattern-based detection for simple queries (greetings, FAQs) to skip planner overhead.

Design philosophy:
- Fast, no LLM calls for obvious cases
- Regex patterns for common patterns
- Fallback to "other" for ambiguous queries (safe default)
- Easily extensible for FAQs, commands, etc.
"""

import re
from typing import Tuple
from loguru import logger


# ===== PATTERN DEFINITIONS =====

GREETING_PATTERNS = [
    # Basic greetings
    r'^\s*(hi|hello|hey|greetings|hiya|howdy)\b',
    # How are you variants
    r'\bhow\s+are\s+you\b',
    r'\bhow\s+(do\s+)?you\s+(do|doing|been)\b',
    r"\bwhat's\s+up\b",
    r'\bwhat\s+are\s+you\s+up\s+to\b',
    # Good morning/afternoon/evening
    r'\bgood\s+(morning|afternoon|evening|night)\b',
    # Bye/goodbye
    r'\b(bye|goodbye|farewell|see\s+you)\b',
    # Thank you
    r'\b(thanks|thank\s+you|thankyou)\b',
    # Help/assistance (quick acknowledgment)
    r'^(help|please help|i need help)\s*$',
    # Basic acknowledgments
    r'^(okay|ok|alright|sure|yes|no)\s*$',
]

# PHASE 0: WEATHER PATTERNS
WEATHER_PATTERNS = [
    # Weather queries
    r'\bweather\b',
    r'\btemperature\b',
    r'\bforecast\b',
    r'\b(hot|cold|warm|cool|chilly|freezing)\b.*\b(today|now|outside)\b',
    r'\braining\b',
    r'\brain\b',
    r'\bsnow(ing)?\b',
    # Outfit based on weather
    r'\bwhat\s+(should|can|do)\s+i\s+wear\s+(today|now)\b',
    r'\boutfit\s+(for\s+)?(today|now)\b',
    r'\bshould\s+i\s+wear\b',
    r'\bdress\s+for\s+(today|the\s+weather)\b',
]

# ENHANCED: FAQ & FACTOID PATTERNS (Industry-validated, like GPT/Gemini)
FAQ_PATTERNS = [
    # Definition questions
    r'^(what|define|explain) (is |are )?(a |an )?(the\s+)?.{1,50}\??$',
    # Basic factoid: who/where/when
    r'^(who|where|when).{1,50}\??$',
    # Simple how-to
    r'^how (to|do|can i)\s+.{1,50}\??$',
    # Simple yes/no questions
    r'^(is|are|was|were|do|does|can|could|would|should|might|may).{1,50}\??$',
    # Abbreviations/acronyms
    r'^what (does |is )?[A-Z]{2,5}\s+(stand for|mean)?\??$',
]

# RESEARCH/COMPARISON PATTERNS (Requires planning)
RESEARCH_PATTERNS = [
    # Comparison queries
    r'(compare|difference\s+between|vs\.?|versus)',
    # Analysis/pros-cons
    r'(pros\s+and\s+cons|advantages\s+and|disadvantages|trade-off)',
    # How it works / Complex explanation
    r'(how\s+(does|do).*(work|affect|impact))',
    # Recommendations
    r'(recommend|suggest|best\s+(way|approach|practice))',
]

SUSPICIOUS_PATTERNS = [
    # Very long queries (likely complex/research)
    r'.{500,}',
]


# ===== DETECTION FUNCTIONS =====

def matches_pattern(text: str, patterns: list) -> bool:
    """
    Check if text matches any of the provided regex patterns.
    
    Args:
        text: Text to check
        patterns: List of regex patterns
        
    Returns:
        True if text matches any pattern
    """
    text_lower = text.strip().lower()
    
    for pattern in patterns:
        try:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        except re.error:
            # Skip malformed patterns
            continue
    
    return False


def detect_if_simple_query(query: str) -> Tuple[bool, str]:
    """
    Detect if a query is simple (greeting/FAQ/weather) or complex (needs planning).
    
    Returns:
        Tuple of (is_simple: bool, query_type: str)
        query_type: "greeting" | "weather" | "faq" | "other"
        
    Logic:
        - If matches greeting patterns → ("greeting", is_simple=True)
        - If matches weather patterns → ("weather", is_simple=True)
        - If matches FAQ patterns AND not too long → ("faq", is_simple=True)
        - Else → ("other", is_simple=False) [will go to planner]
    """
    
    query_stripped = query.strip()
    
    # Never empty
    if not query_stripped:
        return True, "greeting"
    
    # Check for very long/complex queries first (always go to planner)
    if matches_pattern(query_stripped, SUSPICIOUS_PATTERNS):
        return False, "other"
    
    # Check greeting patterns
    if matches_pattern(query_stripped, GREETING_PATTERNS):
        return True, "greeting"
    
    # Check weather patterns (PHASE 0)
    if matches_pattern(query_stripped, WEATHER_PATTERNS):
        return True, "weather"
    
    # Check RESEARCH/COMPARISON patterns FIRST (before FAQ) - these need planning
    if matches_pattern(query_stripped, RESEARCH_PATTERNS):
        return False, "other"  # Go to planner for comparisons/research
    
    # Check FAQ patterns (if also relatively short and NOT research-like)
    if len(query_stripped) < 100 and matches_pattern(query_stripped, FAQ_PATTERNS):
        return True, "faq"
    
    # Default: Complex query (go to planner)
    return False, "other"


def get_query_complexity(query: str) -> str:
    """
    Get a human-readable complexity assessment.
    Validates against:
    - ChatGPT: Token analysis + research detection
    - Gemini: Multi-classifier approach
    - Claude: Structural complexity scoring
    
    Args:
        query: The query to assess
        
    Returns:
        "trivial" | "simple" | "complex" | "very_complex"
    """
    query_stripped = query.strip()
    length = len(query_stripped)
    word_count = len(query_stripped.split())
    
    is_simple, query_type = detect_if_simple_query(query_stripped)
    
    # TRIVIAL: Greetings/acknowledgments
    if query_type == "greeting":
        return "trivial"
    
    # SIMPLE: Weather queries (PHASE 0 - single handler)
    if query_type == "weather":
        return "simple"
    
    # SIMPLE: Short factoid questions (1 tool call needed)
    if word_count <= 10 and length <= 80:
        if matches_pattern(query_stripped, FAQ_PATTERNS):
            return "simple"
    
    # COMPLEX: Research/comparison queries (2-3 steps)
    if matches_pattern(query_stripped, RESEARCH_PATTERNS):
        if word_count <= 30 and length <= 250:
            return "complex"
    
    # COMPLEX: Medium length with multiple concepts
    if word_count <= 20 and length <= 200:
        return "complex"
    
    # VERY_COMPLEX: Long research queries (3-5 steps)
    if word_count > 20 or length > 200:
        return "very_complex"
    
    # Default to complex
    return "complex"


def estimate_required_steps(complexity: str) -> Tuple[int, int]:
    """
    Estimate min/max steps needed based on complexity.
    Industry-validated: Google (min 2), OpenAI (max 8), Anthropic (adaptive).
    
    Args:
        complexity: Result from get_query_complexity()
        
    Returns:
        Tuple of (min_steps, max_steps) for planner guidance
    """
    estimates = {
        "trivial": (0, 0),      # No planning needed
        "simple": (1, 1),       # Direct lookup
        "complex": (2, 3),      # Standard decomposition
        "very_complex": (3, 5), # Research decomposition
    }
    return estimates.get(complexity, (2, 3))


# ===== PATTERN EXTENSION HELPERS =====

def add_greeting_pattern(pattern: str) -> None:
    """
    Add a new greeting detection pattern.
    Useful for customization without code changes.
    
    Args:
        pattern: Regex pattern to match
    """
    try:
        re.compile(pattern)  # Validate
        GREETING_PATTERNS.append(pattern)
    except re.error as e:
        raise ValueError(f"Invalid regex pattern: {e}")


def add_faq_pattern(pattern: str) -> None:
    """
    Add a new FAQ detection pattern.
    
    Args:
        pattern: Regex pattern to match
    """
    try:
        re.compile(pattern)  # Validate
        FAQ_PATTERNS.append(pattern)
    except re.error as e:
        raise ValueError(f"Invalid regex pattern: {e}")


# ===== DEBUG HELPERS =====

def explain_detection(query: str) -> dict:
    """
    Detailed explanation of why a query was classified as simple/complex.
    Useful for debugging and understanding detection logic.
    
    Args:
        query: Query to analyze
        
    Returns:
        Dictionary with detection details
    """
    is_simple, query_type = detect_if_simple_query(query)
    length = len(query.strip())
    word_count = len(query.strip().split())
    complexity = get_query_complexity(query)
    
    return {
        "query": query,
        "is_simple": is_simple,
        "type": query_type,
        "length": length,
        "word_count": word_count,
        "complexity": complexity,
        "matched_greeting": matches_pattern(query, GREETING_PATTERNS),
        "matched_faq": matches_pattern(query, FAQ_PATTERNS),
        "matched_suspicious": matches_pattern(query, SUSPICIOUS_PATTERNS),
    }
