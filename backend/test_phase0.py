"""
Test script for Phase 0: Greeting and Weather Handlers
Run with: python -m backend.test_phase0
"""
import asyncio
from orchestrator.orchestrator import handle_query


async def test_greeting():
    print("\n" + "="*80)
    print("TEST 1: Greeting Handler")
    print("="*80)
    
    greetings = [
        "Hello!",
        "Hi there",
        "How are you?",
        "Good morning",
        "Thanks!",
    ]
    
    for greeting in greetings:
        print(f"\n📝 Query: {greeting}")
        result = handle_query("test_user", greeting)
        print(f"✅ Answer: {result['answer']}")
        print(f"📦 Blocks: {len(result.get('blocks', []))} blocks")
        if result.get('blocks'):
            for block in result['blocks']:
                print(f"   - {block.get('type')}: {block.get('content', '')[:50]}...")


async def test_weather():
    print("\n" + "="*80)
    print("TEST 2: Weather Handler")
    print("="*80)
    
    weather_queries = [
        "What's the weather?",
        "What should I wear today?",
        "Weather in Mumbai",
        "What's the temperature?",
        "Should I wear a jacket?",
    ]
    
    for query in weather_queries:
        print(f"\n📝 Query: {query}")
        result = handle_query("test_user", query)
        print(f"✅ Answer: {result['answer']}")
        print(f"📦 Blocks: {len(result.get('blocks', []))} blocks")
        if result.get('blocks'):
            for block in result['blocks']:
                print(f"   - Type: {block.get('type')}")
                if block.get('type') == 'weather_card':
                    weather = block.get('weather', {})
                    print(f"     Location: {weather.get('location')}")
                    print(f"     Temperature: {weather.get('temperature')}°C")
                    print(f"     Condition: {weather.get('condition')}")
        print(f"🔍 Trace: {result.get('trace', [])[-3:]}")  # Last 3 trace steps


async def main():
    print("\n🚀 Phase 0: Testing Greeting & Weather Handlers")
    print("="*80)
    
    await test_greeting()
    await test_weather()
    
    print("\n" + "="*80)
    print("✅ All tests completed!")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(main())
