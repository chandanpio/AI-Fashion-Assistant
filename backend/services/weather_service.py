"""
Weather Service
Integrates with OpenWeatherMap API for real-time weather data
"""
import os
import httpx
from typing import Dict, Optional
from loguru import logger


class WeatherService:
    """
    Weather service using OpenWeatherMap API for real-time data.
    Falls back to mock data if API key is not available.
    """
    
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
        self.forecast_url = "https://api.openweathermap.org/data/2.5/forecast"  # 5-day forecast
        self.timeout = 5  # seconds
        
        if not self.api_key:
            logger.warning("⚠️ OPENWEATHER_API_KEY not set. Weather service will use mock data.")
        else:
            logger.info("✅ OpenWeather API configured. Using real-time weather data.")
    
    async def get_current_weather(self, city: str = "Mumbai") -> Optional[Dict]:
        """
        Get current weather for a city from OpenWeather API.
        
        Args:
            city: City name (default: Mumbai)
            
        Returns:
            {
                "temp": 28,
                "feels_like": 30,
                "condition": "Clear",
                "description": "clear sky",
                "humidity": 65,
                "wind_speed": 3.5,
                "icon": "01d",
                "city": "Mumbai"
            }
        """
        # If no API key, use mock data
        if not self.api_key:
            return self._get_mock_weather(city)
        
        # Try to fetch real weather data from API
        try:
            weather_data = await self._fetch_from_api(city)
            if weather_data:
                return weather_data
        except Exception as e:
            logger.error(f"❌ OpenWeather API error: {str(e)}. Falling back to mock data.")
        
        # Fallback to mock data if API fails
        return self._get_mock_weather(city)
    
    async def _fetch_from_api(self, city: str) -> Optional[Dict]:
        """
        Fetch weather data from OpenWeatherMap API
        
        Args:
            city: City name
            
        Returns:
            Formatted weather dict or None if request fails
        """
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"  # Get temperature in Celsius
            }
            
            logger.debug(f"🌐 Fetching weather for {city} from OpenWeather API...")
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
            
            data = response.json()
            
            # Parse OpenWeather API response
            weather_info = {
                "temp": int(data["main"]["temp"]),
                "feels_like": int(data["main"]["feels_like"]),
                "temp_min": int(data["main"]["temp_min"]),
                "temp_max": int(data["main"]["temp_max"]),
                "condition": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "humidity": data["main"]["humidity"],
                "wind_speed": data["wind"]["speed"],
                "pressure": data["main"]["pressure"],
                "icon": data["weather"][0]["icon"],
                "city": data["name"],
                "country": data["sys"]["country"],
                "visibility": data.get("visibility", 0) / 1000,  # Convert to km
                "clouds": data["clouds"]["all"],
            }
            
            logger.info(f"✅ Weather API success: {weather_info['city']} - {weather_info['temp']}°C, {weather_info['condition']}")
            
            return weather_info
            
        except httpx.TimeoutException:
            logger.error(f"⏱️ Weather API timeout for {city}")
            return None
        except httpx.HTTPError as e:
            logger.error(f"🔴 Weather API HTTP error: {str(e)}")
            return None
        except (KeyError, ValueError) as e:
            logger.error(f"❌ Error parsing weather API response: {str(e)}")
            return None
    
    async def get_forecast(self, city: str = "Mumbai") -> Optional[list]:
        """
        Get 7-day forecast for a city from OpenWeather API.
        
        Args:
            city: City name (default: Mumbai)
            
        Returns:
            List of forecast days:
            [
                {
                    "day": "Mon",
                    "high": 35,
                    "low": 28,
                    "condition": "Clear",
                    "description": "clear sky",
                    "humidity": 65,
                    "wind_speed": 3.5,
                    "icon": "01d"
                },
                ...
            ]
        """
        # If no API key, use mock forecast
        if not self.api_key:
            return self._get_mock_forecast(city)
        
        # Try to fetch real forecast data from API
        try:
            forecast_data = await self._fetch_forecast_from_api(city)
            if forecast_data:
                return forecast_data
        except Exception as e:
            logger.error(f"❌ OpenWeather Forecast API error: {str(e)}. Falling back to mock forecast.")
        
        # Fallback to mock forecast if API fails
        return self._get_mock_forecast(city)
    
    async def _fetch_forecast_from_api(self, city: str) -> Optional[list]:
        """
        Fetch 5-day/3-hour forecast from OpenWeatherMap API
        
        Args:
            city: City name
            
        Returns:
            List of 7 daily forecasts or None if request fails
        """
        try:
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"  # Get temperature in Celsius
            }
            
            logger.debug(f"🌐 Fetching forecast for {city} from OpenWeather API...")
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.forecast_url, params=params)
                response.raise_for_status()
            
            data = response.json()
            
            # Group forecast by day (5-day forecast, multiple entries per day)
            daily_forecasts = {}
            
            for forecast in data["list"]:
                # Get the date from the forecast
                date_str = forecast["dt_txt"].split(" ")[0]  # YYYY-MM-DD
                
                # Skip if we already have this day
                if date_str not in daily_forecasts:
                    daily_forecasts[date_str] = {
                        "day": self._get_day_name(forecast["dt"]),
                        "high": int(forecast["main"]["temp_max"]),
                        "low": int(forecast["main"]["temp_min"]),
                        "condition": forecast["weather"][0]["main"],
                        "description": forecast["weather"][0]["description"],
                        "humidity": forecast["main"]["humidity"],
                        "wind_speed": forecast["wind"]["speed"],
                        "icon": forecast["weather"][0]["icon"],
                    }
            
            # Convert to list and limit to 7 days
            forecast_list = list(daily_forecasts.values())[:7]
            
            logger.info(f"✅ Forecast API success: Got {len(forecast_list)} days for {city}")
            
            return forecast_list
            
        except httpx.TimeoutException:
            logger.error(f"⏱️ Forecast API timeout for {city}")
            return None
        except httpx.HTTPError as e:
            logger.error(f"🔴 Forecast API HTTP error: {str(e)}")
            return None
        except (KeyError, ValueError) as e:
            logger.error(f"❌ Error parsing forecast API response: {str(e)}")
            return None
    
    @staticmethod
    def _get_day_name(timestamp: int) -> str:
        """Convert Unix timestamp to day name (Mon, Tue, etc.)"""
        from datetime import datetime
        day_obj = datetime.fromtimestamp(timestamp)
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        return day_names[day_obj.weekday()]
    
    
    def _get_mock_weather(self, city: str = "Mumbai") -> Dict:
        """Mock weather data for testing - includes all required fields"""
        # Different mock data for different cities
        mock_data = {
            "mumbai": {
                "temp": 32,
                "feels_like": 35,
                "temp_min": 28,
                "temp_max": 35,
                "condition": "Partly Cloudy",
                "description": "warm and humid",
                "humidity": 75,
                "wind_speed": 4.5,
                "icon": "02d",
                "visibility": 8.0,
                "pressure": 1005,
                "clouds": 40,
            },
            "delhi": {
                "temp": 28,
                "feels_like": 30,
                "temp_min": 22,
                "temp_max": 35,
                "condition": "Clear",
                "description": "clear sky",
                "humidity": 45,
                "wind_speed": 3.0,
                "icon": "01d",
                "visibility": 10.0,
                "pressure": 1010,
                "clouds": 5,
            },
            "bangalore": {
                "temp": 24,
                "feels_like": 24,
                "temp_min": 20,
                "temp_max": 28,
                "condition": "Cloudy",
                "description": "pleasant weather",
                "humidity": 60,
                "wind_speed": 2.5,
                "icon": "03d",
                "visibility": 9.0,
                "pressure": 1008,
                "clouds": 50,
            },
            "odisha": {
                "temp": 28,
                "feels_like": 29,
                "temp_min": 25,
                "temp_max": 32,
                "condition": "Clouds",
                "description": "few clouds",
                "humidity": 58,
                "wind_speed": 2.66,
                "icon": "02n",
                "visibility": 10.0,
                "pressure": 1007,
                "clouds": 11,
            },
            "bhubaneswar": {
                "temp": 28,
                "feels_like": 29,
                "temp_min": 25,
                "temp_max": 32,
                "condition": "Clouds",
                "description": "scattered clouds",
                "humidity": 60,
                "wind_speed": 3.2,
                "icon": "03d",
                "visibility": 10.0,
                "pressure": 1007,
                "clouds": 30,
            },
            "cuttack": {
                "temp": 29,
                "feels_like": 30,
                "temp_min": 26,
                "temp_max": 33,
                "condition": "Partly Cloudy",
                "description": "partly cloudy",
                "humidity": 55,
                "wind_speed": 2.8,
                "icon": "02d",
                "visibility": 10.0,
                "pressure": 1006,
                "clouds": 25,
            },
        }
        
        city_lower = city.lower()
        # Try exact match first
        if city_lower in mock_data:
            data = mock_data[city_lower]
        else:
            # Try to find partial match (e.g., "Odisha" matches "odisha")
            for key in mock_data.keys():
                if key in city_lower or city_lower in key:
                    data = mock_data[key]
                    break
            else:
                # Default to Mumbai if no match found
                data = mock_data["mumbai"]
        
        data["city"] = city
        return data
    
    def _get_mock_forecast(self, city: str = "Mumbai") -> list:
        """Mock 7-day forecast data for testing"""
        # Base forecast template
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        
        # Different forecast patterns for different cities
        forecast_data = {
            "mumbai": [
                {"day": "Mon", "high": 35, "low": 28, "condition": "Partly Cloudy", "description": "warm and humid", "humidity": 75, "wind_speed": 4.5, "icon": "02d"},
                {"day": "Tue", "high": 34, "low": 27, "condition": "Rainy", "description": "light rain expected", "humidity": 85, "wind_speed": 5.0, "icon": "10d"},
                {"day": "Wed", "high": 32, "low": 26, "condition": "Cloudy", "description": "overcast", "humidity": 80, "wind_speed": 4.2, "icon": "04d"},
                {"day": "Thu", "high": 33, "low": 27, "condition": "Partly Cloudy", "description": "warm", "humidity": 72, "wind_speed": 4.0, "icon": "02d"},
                {"day": "Fri", "high": 35, "low": 28, "condition": "Clear", "description": "sunny", "humidity": 65, "wind_speed": 3.5, "icon": "01d"},
                {"day": "Sat", "high": 36, "low": 29, "condition": "Clear", "description": "very sunny", "humidity": 60, "wind_speed": 3.0, "icon": "01d"},
                {"day": "Sun", "high": 34, "low": 28, "condition": "Partly Cloudy", "description": "warm and humid", "humidity": 70, "wind_speed": 4.0, "icon": "02d"},
            ],
            "delhi": [
                {"day": "Mon", "high": 35, "low": 22, "condition": "Clear", "description": "sunny and warm", "humidity": 45, "wind_speed": 3.0, "icon": "01d"},
                {"day": "Tue", "high": 36, "low": 23, "condition": "Clear", "description": "very sunny", "humidity": 40, "wind_speed": 2.8, "icon": "01d"},
                {"day": "Wed", "high": 34, "low": 21, "condition": "Partly Cloudy", "description": "warm", "humidity": 50, "wind_speed": 3.5, "icon": "02d"},
                {"day": "Thu", "high": 33, "low": 20, "condition": "Cloudy", "description": "partly cloudy", "humidity": 55, "wind_speed": 4.0, "icon": "03d"},
                {"day": "Fri", "high": 32, "low": 19, "condition": "Rainy", "description": "showers expected", "humidity": 70, "wind_speed": 4.5, "icon": "10d"},
                {"day": "Sat", "high": 31, "low": 20, "condition": "Rainy", "description": "rain possible", "humidity": 75, "wind_speed": 4.2, "icon": "10d"},
                {"day": "Sun", "high": 33, "low": 21, "condition": "Partly Cloudy", "description": "clearing up", "humidity": 60, "wind_speed": 3.5, "icon": "02d"},
            ],
            "bangalore": [
                {"day": "Mon", "high": 28, "low": 20, "condition": "Cloudy", "description": "pleasant weather", "humidity": 60, "wind_speed": 2.5, "icon": "03d"},
                {"day": "Tue", "high": 27, "low": 19, "condition": "Rainy", "description": "light showers", "humidity": 75, "wind_speed": 3.0, "icon": "10d"},
                {"day": "Wed", "high": 26, "low": 18, "condition": "Cloudy", "description": "overcast", "humidity": 70, "wind_speed": 2.8, "icon": "04d"},
                {"day": "Thu", "high": 27, "low": 19, "condition": "Partly Cloudy", "description": "pleasant", "humidity": 65, "wind_speed": 2.5, "icon": "02d"},
                {"day": "Fri", "high": 28, "low": 20, "condition": "Clear", "description": "clear skies", "humidity": 55, "wind_speed": 2.0, "icon": "01d"},
                {"day": "Sat", "high": 29, "low": 21, "condition": "Clear", "description": "sunny", "humidity": 50, "wind_speed": 2.2, "icon": "01d"},
                {"day": "Sun", "high": 27, "low": 20, "condition": "Partly Cloudy", "description": "pleasant", "humidity": 60, "wind_speed": 2.5, "icon": "02d"},
            ],
        }
        
        city_lower = city.lower()
        
        # Get forecast for city or use default
        if city_lower in forecast_data:
            return forecast_data[city_lower]
        else:
            # Default to a generic forecast
            return forecast_data["bangalore"]
    
    def get_outfit_suggestion(self, temp: int, condition: str) -> str:
        """
        Simple rule-based outfit suggestion
        
        TODO: Replace with wardrobe-based suggestions in Phase 1
        """
        if temp >= 30:
            return "It's hot! 🌞 Wear light, breathable cotton clothes. Consider shorts, t-shirts, or summer dresses. Stay cool and comfortable!"
        elif temp >= 25:
            return "Pleasant weather! 😊 Casual wear like jeans and a t-shirt or a light dress would be perfect. Add a light scarf for style!"
        elif temp >= 20:
            return "Slightly cool. 🍂 A light jacket or cardigan over your outfit would be comfortable. Perfect for layering!"
        elif temp >= 15:
            return "It's getting cold. 🧥 Wear a warm sweater or hoodie. Consider layering with a jacket. Don't forget your favorite scarf!"
        else:
            return "It's cold! ❄️ Wear a jacket, scarf, and warm layers. Time to break out that cozy winter coat!"


# Global instance
weather_service = WeatherService()
