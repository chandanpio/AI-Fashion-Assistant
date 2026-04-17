"""
Intent Detection Engine

Detects query intent using pattern matching (no LLM cost).
Runs BEFORE planner to affect query processing strategy.
"""

import re
from typing import Literal


IntentType = Literal["greeting", "comparison", "visual", "process", "calculation", "data", "analytics", "card", "explanation"]


# Pattern-based intent detection (zero LLM cost)
INTENT_PATTERNS = {
    "card": [
        r"\bcard\s+view\b",        # Word boundary for "card view"
        r"\bshow\b.*\bcard\s+view\b",  # "show ... card view"
        r"\bcard\s+layout\b",       # "card layout"
        r"\bcards?\s+for\b",        # "cards for"
        r"\bdisplay.*\bcards?\b",   # "display cards"
    ],
    "greeting": [
        r"^\s*(hi|hello|hey|greetings?|what'?s up|good (morning|afternoon|evening))",
        r"how\s+are\s+you",
        r"how'?re?\s+you",
    ],
    "comparison": [
        r"compare\s+",
        r"comparison\s+(between|of|with)",  # Added this pattern
        r"create\s+a?\s+(comparison|compare)",  # Added this pattern
        r"difference\s+(between|of)",
        r"vs\.?|versus",
        r"which\s+is\s+(better|more|best)",
        r"advantage[s]?\s+of",
        r"contrast",  # Added this pattern
    ],
    "visual": [
        r"diagram\s+of",
        r"show\s+(me\s+)?(a\s+)?diagram",
        r"display\s+(me\s+)?(a\s+)?diagram",
        r"visualize\s+(me\s+)?(a\s+)?diagram",
        r"draw\s+(me\s+)?(a\s+)?diagram",
        r"flowchart\s+of",
        r"architecture\s+(diagram|visual)",
        r"show\s+me",
        r"visualize",
        r"image[s]?\s+of",
        r"picture[s]?\s+of",
        r"screenshot[s]?",
    ],
    "process": [
        r"how\s+to",
        r"step[s]?\s+(to|for)",
        r"install",
        r"setup",
        r"configure",
        r"tutorial",
        r"guide",
        r"procedure",
    ],
    "calculation": [
        r"calculate\b",
        r"compute\b",
        r"math",
        r"arithmetic",
        r"sum\s+of",
        r"total\s+of",
        r"multiply|multiplication",
        r"divide|division",
        r"square\s+root",
        r"sqrt",
        r"power\s+of",
        r"\d+\s*[-+*/%]\s*\d+",  # Simple arithmetic
        r"what\s+is\s+\d+",  # Questions starting with numbers
    ],
    "data": [
        r"list\s+",
        r"table\s+of",
        r"breakdown\s+of",
        r"summary\s+of",
        r"details?\s+of",
        r"specifications?",
    ],
    "analytics": [
        r"chart",
        r"graph",
        r"plot",
        r"trend",
        r"revenue|sales|growth",
        r"metrics?",
        r"statistics?",
        r"data\s+visualization",
    ],
}


def detect_query_intent(query: str) -> IntentType:
    """
    Detect query intent using pattern matching.
    
    Returns one of:
    - "greeting": Casual greetings
    - "comparison": Compare two things
    - "visual": Show images/diagrams
    - "card": Show as card view/layout 🚀 FAST
    - "process": How-to, step-by-step
    - "calculation": Math problems, arithmetic operations
    - "data": Lists, tables, summaries
    - "analytics": Charts, graphs, trends
    - "explanation": Default for complex queries
    
    Args:
        query: User's natural language query
        
    Returns:
        Intent type as string
    """
    import re
    from loguru import logger
    
    query_lower = query.lower().strip()
    
    logger.debug(f"\n🔎 INTENT DETECTOR")
    logger.debug(f"  Query: '{query}'")
    logger.debug(f"  Query lower: '{query_lower}'")
    
    # ✅ CHECK CARD INTENT FIRST (High priority for FAST card rendering) 🚀
    if "card" in INTENT_PATTERNS:
        logger.debug(f"  Checking CARD patterns ({len(INTENT_PATTERNS['card'])} patterns)...")
        for i, pattern in enumerate(INTENT_PATTERNS["card"]):
            try:
                match = re.search(pattern, query_lower, re.IGNORECASE)
                if match:
                    logger.debug(f"    ✅ Pattern {i} MATCHED: {pattern}")
                    logger.debug(f"       → Returning CARD intent (FAST rendering) 🚀")
                    return "card"
            except Exception as e:
                logger.debug(f"    ❌ Pattern {i} error: {e}")
    
    # Check visual intent next (diagrams are high priority)
    if "visual" in INTENT_PATTERNS:
        logger.debug(f"  Checking VISUAL patterns ({len(INTENT_PATTERNS['visual'])} patterns)...")
        for i, pattern in enumerate(INTENT_PATTERNS["visual"]):
            try:
                match = re.search(pattern, query_lower, re.IGNORECASE)
                if match:
                    logger.debug(f"    ✅ Pattern {i} MATCHED: {pattern}")
                    logger.debug(f"       → Returning VISUAL intent")
                    return "visual"
            except Exception as e:
                logger.debug(f"    ❌ Pattern {i} error: {e}")
    
    # Check each other pattern group
    for intent, patterns in INTENT_PATTERNS.items():
        if intent in ["visual", "card"]:  # Already checked above
            continue
        
        for pattern in patterns:
            try:
                if re.search(pattern, query_lower, re.IGNORECASE):
                    logger.debug(f"  Matched {intent}: {pattern}")
                    return intent
            except Exception as e:
                pass  # Skip invalid patterns
    
    # Default: explanation (complex/knowledge query)
    logger.debug(f"  No patterns matched - returning EXPLANATION")
    return "explanation"


def explain_detection(query: str) -> dict:
    """
    Explain why a query was classified as a certain intent.
    Useful for debugging.
    
    Args:
        query: User's query
        
    Returns:
        Dict with detection details
    """
    intent = detect_query_intent(query)
    query_lower = query.lower()
    
    matched_patterns = []
    if intent in INTENT_PATTERNS:
        for pattern in INTENT_PATTERNS[intent]:
            if re.search(pattern, query_lower):
                matched_patterns.append(pattern)
    
    return {
        "intent": intent,
        "query": query,
        "query_length": len(query),
        "matched_patterns": matched_patterns[:3],  # Top 3 matches
        "confidence": "high" if matched_patterns else "default",
    }
