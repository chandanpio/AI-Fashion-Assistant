# ❌ COMMENTED OUT: LLM loading disabled
# from generation.llm import get_llm
# llm = get_llm()
llm = None


def detect_intent_llm(query: str) -> str:
    prompt = f"""
Classify the user query into ONE category:

- greet (greetings, hi, hello, hey, how are you, good morning, good afternoon, etc.)
- knowledge (documents, facts, explanations)
- wear (clothes, outfits, dressing)

Return ONLY the category name.

Query:
{query}
"""
    response = llm.invoke(prompt)
    
    # Extract content from AIMessage if needed
    if hasattr(response, "content"):
        response = response.content
    
    return response.strip().lower()

def greet_user_response(query: str) -> str:
    prompt = f"""
Respond with a BRIEF, friendly greeting (1-2 sentences max).
Optionally ask what they'd like to know about.

Query: {query}

Keep it short and natural."""
    response = llm.invoke(prompt)
    
    # Extract content from AIMessage if needed
    if hasattr(response, "content"):
        response = response.content
    
    return response.strip().lower()

def llm_response(query: str) -> str:
    prompt = f"""
Answer this query BRIEFLY and DIRECTLY (2-3 sentences max).
This is a fallback when no documents are available.

Query: {query}

Be concise and helpful."""
    response = llm.invoke(prompt)
    
    # Extract content from AIMessage if needed
    if hasattr(response, "content"):
        response = response.content
    
    return response.strip().lower()
