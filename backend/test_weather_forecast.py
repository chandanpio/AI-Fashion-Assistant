"""
Test script for Weather Forecast Integration
Tests the end-to-end flow of fetching weather and forecast data
"""
import asyncio
from services.weather_service import weather_service


async def test_forecast():
    print("\n" + "="*80)
    print("TEST: Weather Forecast Service")
    print("="*80)
    
    cities = ["Mumbai", "Delhi", "Bangalore", "Odisha"]
    
    for city in cities:
        print(f"\n\n📍 Testing forecast for {city}")
        print("-" * 60)
        
        # Fetch current weather
        weather = await weather_service.get_current_weather(city)
        if weather:
            print(f"✅ Current Weather for {city}:")
            print(f"   Temp: {weather.get('temp')}°C (feels like {weather.get('feels_like')}°C)")
            print(f"   Condition: {weather.get('condition')}")
            print(f"   Humidity: {weather.get('humidity')}%")
            print(f"   Wind Speed: {weather.get('wind_speed')} m/s")
        else:
            print(f"❌ Failed to fetch weather for {city}")
            continue
        
        # Fetch forecast
        forecast = await weather_service.get_forecast(city)
        if forecast:
            print(f"\n✅ 7-Day Forecast for {city}:")
            for day in forecast:
                print(f"   {day['day']:3s}: {day['high']:2d}°C / {day['low']:2d}°C - {day['condition']:15s}")
                print(f"          {day['description']}, Humidity: {day['humidity']}%, Wind: {day['wind_speed']:.1f} m/s")
        else:
            print(f"❌ Failed to fetch forecast for {city}")


if __name__ == "__main__":
    asyncio.run(test_forecast())
    print("\n✅ Test completed!")
