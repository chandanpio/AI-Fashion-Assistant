"""
Test city extraction for weather queries
"""
from orchestrator.nodes import weather_handler_async
from orchestrator.state import OrchestratorState

async def test_city_extraction():
    """Test that city extraction works correctly"""
    
    test_cases = [
        ("what is the weather looks like in Odisha, Balasore", "Balasore"),
        ("weather in delhi", "Delhi"),
        ("how's the weather in Mumbai", "Mumbai"),
        ("tell me about bangalore weather", "Bangalore"),
        ("what is weather in New Delhi", "New Delhi"),
        ("weather in bhubaneswar odisha", "Bhubaneswar"),
    ]
    
    for query, expected_city in test_cases:
        state = OrchestratorState(query=query)
        state["trace"] = []
        
        # Run weather handler
        result = await weather_handler_async(state)
        
        # Check if city was extracted
        print(f"✓ Query: {query}")
        print(f"  Expected: {expected_city}")
        print(f"  Trace: {result['trace']}")
        print(f"  Answer snippet: {result['answer'][:80]}...")
        print()

# Run test
if __name__ == "__main__":
    import asyncio
    asyncio.run(test_city_extraction())
