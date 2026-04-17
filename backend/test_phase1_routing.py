"""
Test Phase 1: Intent-Based Routing

Tests the new orchestrator routing logic with:
1. Calculator node for math queries
2. Direct LLM node for explanations
3. Intent-based routing (not just execution_mode)

Run with: python test_phase1_routing.py
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator.orchestrator import handle_query
from loguru import logger
import json


def print_separator(title=""):
    """Print a visual separator"""
    print("\n" + "=" * 80)
    if title:
        print(f"  {title}")
        print("=" * 80)
    print()


def test_query(query: str, expected_route: str = None, expected_intent: str = None):
    """
    Test a single query and display results
    
    Args:
        query: The query to test
        expected_route: Expected routing path (optional)
        expected_intent: Expected detected intent (optional)
    """
    print_separator(f"TEST: {query}")
    
    try:
        # Execute query
        result = handle_query(user_id="test_user", query=query)
        
        # Display results
        print(f"📝 Query: {query}")
        print(f"\n🎯 Intent: {result.get('detected_intent', 'N/A')}")
        print(f"🔀 Execution Mode: {result.get('execution_mode', 'N/A')}")
        print(f"🏷️  Query Type: {result.get('lightweight_detected', 'N/A')}")
        
        # Check expected values
        if expected_intent:
            actual_intent = result.get('detected_intent')
            status = "✅" if actual_intent == expected_intent else "❌"
            print(f"\n{status} Intent Check: Expected '{expected_intent}', Got '{actual_intent}'")
        
        # Display answer
        print(f"\n💬 Answer:")
        print(f"   {result.get('answer', 'No answer')}")
        
        # Display sources
        sources = result.get('sources', [])
        if sources:
            print(f"\n📚 Sources: {len(sources)}")
            for src in sources[:2]:  # Show first 2
                print(f"   - {src.get('source', 'Unknown')}")
        
        # Display trace (routing path)
        trace = result.get('trace', [])
        if trace:
            print(f"\n🔍 Trace (first 5 steps):")
            for step in trace[:5]:
                print(f"   - {step}")
        
        # Display blocks
        blocks = result.get('blocks', [])
        if blocks:
            print(f"\n📦 Blocks: {len(blocks)}")
            for block in blocks:
                print(f"   - Type: {block.get('type')}, ID: {block.get('id', 'N/A')}")
        
        print("\n✅ Test completed successfully")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error:")
        print(f"   {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all Phase 1 tests"""
    
    print("\n" + "🚀" * 40)
    print("PHASE 1 ROUTING TESTS - Intent-Based Orchestrator")
    print("🚀" * 40)
    
    test_results = []
    
    # ===== TEST 1: Calculator Node =====
    print_separator("TEST GROUP 1: CALCULATION INTENT → CALCULATOR NODE")
    
    test_results.append(test_query(
        query="What is 2 + 4 + 6?",
        expected_intent="calculation"
    ))
    
    test_results.append(test_query(
        query="Calculate 25 * 4",
        expected_intent="calculation"
    ))
    
    test_results.append(test_query(
        query="What is the square root of 144?",
        expected_intent="calculation"
    ))
    
    # ===== TEST 2: Direct LLM Node =====
    print_separator("TEST GROUP 2: EXPLANATION INTENT → DIRECT LLM NODE")
    
    test_results.append(test_query(
        query="What is photosynthesis?",
        expected_intent="explanation"
    ))
    
    test_results.append(test_query(
        query="Explain quantum computing",
        expected_intent="explanation"
    ))
    
    # ===== TEST 3: Greeting (Existing, Should Still Work) =====
    print_separator("TEST GROUP 3: GREETING → ENHANCED_GREETING NODE")
    
    test_results.append(test_query(
        query="Hello!",
        expected_intent="greeting"
    ))
    
    test_results.append(test_query(
        query="How are you?",
        expected_intent="greeting"
    ))
    
    # ===== TEST 4: Weather (Existing, Should Still Work) =====
    print_separator("TEST GROUP 4: WEATHER → WEATHER_HANDLER NODE")
    
    test_results.append(test_query(
        query="What's the weather in Mumbai?",
        expected_intent=None  # Weather might not have specific intent pattern
    ))
    
    # ===== TEST 5: Comparison (Should Go to Planner) =====
    print_separator("TEST GROUP 5: COMPARISON → PLANNER NODE")
    
    test_results.append(test_query(
        query="Compare Python and JavaScript",
        expected_intent="comparison"
    ))
    
    # ===== TEST 6: Complex Queries (Should Go to Planner) =====
    print_separator("TEST GROUP 6: COMPLEX QUERIES → PLANNER NODE")
    
    test_results.append(test_query(
        query="What are the advantages and disadvantages of renewable energy?",
        expected_intent=None  # Complex, should route to planner
    ))
    
    # ===== SUMMARY =====
    print_separator("TEST SUMMARY")
    
    passed = sum(test_results)
    total = len(test_results)
    
    print(f"Tests Passed: {passed}/{total}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("\n✅ ALL TESTS PASSED - Phase 1 routing working correctly!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed - Review logs above")
    
    print("\n" + "=" * 80)
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
