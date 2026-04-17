"""
Debug script to test weather forecast data flow
Tests if forecast data is correctly structured and populated
"""
import asyncio
import json
from services.weather_service import weather_service
from orchestrator.tools import weather_search


async def test_weather_service_forecast():
    """Test weather service directly"""
    print("\n" + "="*80)
    print("TEST 1: Weather Service Forecast")
    print("="*80)
    
    city = "Delhi"
    
    # Get current weather
    weather = await weather_service.get_current_weather(city)
    print(f"\n✅ Current weather for {city}:")
    print(f"   Temp: {weather['temp']}°C")
    print(f"   Condition: {weather['condition']}")
    
    # Get forecast
    forecast = await weather_service.get_forecast(city)
    print(f"\n✅ Forecast for {city}: {len(forecast)} days")
    for day in forecast:
        print(f"   {day['day']:3s}: {day['high']:2d}°C / {day['low']:2d}°C - {day['condition']}")
    
    # Check structure
    if forecast and len(forecast) > 0:
        print(f"\n📊 First forecast item structure:")
        first_day = forecast[0]
        print(f"   Keys: {list(first_day.keys())}")
        for key, value in first_day.items():
            print(f"   - {key}: {value}")
    

def test_weather_search_tool():
    """Test weather_search tool directly"""
    print("\n" + "="*80)
    print("TEST 2: Weather Search Tool")
    print("="*80)
    
    # Test weather search with forecast request
    result_str = weather_search("Delhi weather forecast")
    print(f"\n✅ Weather search result:")
    print(f"   Raw result type: {type(result_str)}")
    
    try:
        result = json.loads(result_str)
        print(f"   Parsed JSON: {json.dumps(result, indent=2)[:500]}...")
        
        # Check forecast structure
        if "forecast_days" in result:
            print(f"\n📊 Forecast in tool result:")
            print(f"   Count: {len(result['forecast_days'])}")
            print(f"   First day: {result['forecast_days'][0]}")
        else:
            print(f"\n❌ No forecast_days in result!")
    except json.JSONDecodeError as e:
        print(f"   ❌ Failed to parse JSON: {e}")
        print(f"   Result: {result_str[:200]}...")


async def main():
    print("\n🌦️  WEATHER FORECAST DEBUG TESTS")
    print("="*80)
    
    # Test 1: Direct weather service
    await test_weather_service_forecast()
    
    # Test 2: Weather search tool
    test_weather_search_tool()
    
    print("\n✅ Tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
