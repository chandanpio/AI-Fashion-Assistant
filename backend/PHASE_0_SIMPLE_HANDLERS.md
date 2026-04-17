# Phase 0: Simple Query Handlers - Implementation Guide

**Goal:** Test UI integration with greeting and weather responses before building full fashion features  
**Timeline:** 2-3 days  
**Prerequisites:** Current backend setup (FastAPI + LangGraph)  

---

## 🎯 What We're Building

### Simple Handlers
1. **Greeting Handler** - Friendly responses to hi/hello/how are you
2. **Weather Handler** - Current weather + outfit suggestions (generic for now)

### Why This Approach?
✅ **Fast validation** - See how blocks render in UI  
✅ **Low risk** - No database, no auth complexity  
✅ **Reusable** - Code will be reused in full implementation  
✅ **Google Auth Ready** - Structure supports future Google integration  

---

## 📁 Files to Create/Modify

```
backend/
├── services/
│   ├── __init__.py               # NEW
│   └── weather_service.py        # NEW - Weather API integration
├── orchestrator/
│   ├── nodes.py                  # MODIFY - Add greeting_handler, weather_handler
│   └── orchestrator.py           # MODIFY - Wire new handlers
└── config/
    └── settings.py               # MODIFY - Add weather API key
```

---

## 🔧 Step 1: Weather Service (30 min)

### Create `backend/services/__init__.py`

```python
# Empty file to make services a package
```

### Create `backend/services/weather_service.py`

```python
"""
Weather Service
Uses OpenWeatherMap API (free tier: 1000 calls/day)
"""
import os
import httpx
from typing import Dict, Optional
from loguru import logger


class WeatherService:
    """
    Simple weather service using OpenWeatherMap API
    Free tier: https://openweathermap.org/api
    """
    
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5"
        
        if not self.api_key:
            logger.warning("OPENWEATHER_API_KEY not set. Weather features will use mock data.")
    
    async def get_current_weather(self, city: str = "Mumbai") -> Optional[Dict]:
        """
        Get current weather for a city
        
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
                "icon": "01d"
            }
        """
        if not self.api_key:
            return self._get_mock_weather()
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric"  # Celsius
                    },
                    timeout=5.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "temp": round(data["main"]["temp"]),
                        "feels_like": round(data["main"]["feels_like"]),
                        "condition": data["weather"][0]["main"],
                        "description": data["weather"][0]["description"],
                        "humidity": data["main"]["humidity"],
                        "wind_speed": data["wind"]["speed"],
                        "icon": data["weather"][0]["icon"],
                        "city": city
                    }
                else:
                    logger.error(f"Weather API error: {response.status_code}")
                    return self._get_mock_weather()
                    
        except Exception as e:
            logger.exception("Failed to fetch weather")
            return self._get_mock_weather()
    
    def _get_mock_weather(self) -> Dict:
        """Mock weather data for testing"""
        return {
            "temp": 28,
            "feels_like": 30,
            "condition": "Clear",
            "description": "clear sky",
            "humidity": 65,
            "wind_speed": 3.5,
            "icon": "01d",
            "city": "Mumbai"
        }
    
    def get_outfit_suggestion(self, temp: int, condition: str) -> str:
        """
        Simple rule-based outfit suggestion
        
        TODO: Replace with wardrobe-based suggestions in Phase 1
        """
        if temp >= 30:
            return "It's hot! Wear light, breathable cotton clothes. Consider shorts, t-shirts, or summer dresses."
        elif temp >= 25:
            return "Pleasant weather! Casual wear like jeans and a t-shirt or a light dress would be perfect."
        elif temp >= 20:
            return "Slightly cool. A light jacket or cardigan over your outfit would be comfortable."
        elif temp >= 15:
            return "It's getting cold. Wear a warm sweater or hoodie. Consider layering."
        else:
            return "It's cold! Wear a jacket, scarf, and warm layers. Don't forget a coat!"


# Global instance
weather_service = WeatherService()
```

---

## 🔧 Step 2: Update Settings (5 min)

### Modify `backend/config/settings.py`

Add at the end of the Settings class:

```python
class Settings(BaseSettings):
    # ... existing fields ...
    
    # =========================
    # Weather API
    # =========================
    OPENWEATHER_API_KEY: str | None = os.getenv("OPENWEATHER_API_KEY")
```

---

## 🔧 Step 3: Enhanced Handler Nodes (45 min)

### Modify `backend/orchestrator/nodes.py`

Add these new functions:

```python
# Add at the top with other imports
from services.weather_service import weather_service
import asyncio


# ===== ENHANCED GREETING HANDLER =====

def enhanced_greeting_node(state: OrchestratorState) -> OrchestratorState:
    """
    Enhanced greeting handler with personality and quick actions
    """
    query = state["query"].lower()
    
    # Determine greeting type
    if any(word in query for word in ["hi", "hello", "hey", "greetings"]):
        greeting_response = "Hello! 👋 I'm your AI Fashion Assistant. How can I help you style your wardrobe today?"
    elif "how are you" in query or "how do you do" in query:
        greeting_response = "I'm doing great, thank you for asking! Ready to help you look your best. What would you like help with?"
    elif any(word in query for word in ["bye", "goodbye", "see you"]):
        greeting_response = "Goodbye! Have a stylish day! 👗✨"
    elif any(word in query for word in ["thank", "thanks"]):
        greeting_response = "You're welcome! Happy to help with your fashion needs anytime! 😊"
    else:
        greeting_response = "Hi there! I'm your AI Fashion Assistant. Ask me about outfits, weather, or styling tips!"
    
    state["answer"] = greeting_response
    state["sources"] = []
    
    # Add simple greeting block (markdown)
    state["blocks"] = [
        {
            "type": "markdown",
            "id": f"greeting_{hash(greeting_response)}",
            "content": greeting_response
        }
    ]
    
    state["trace"].append("✅ Responded with friendly greeting")
    
    return state


# ===== WEATHER OUTFIT HANDLER =====

async def weather_handler_async(state: OrchestratorState) -> OrchestratorState:
    """
    Weather-based outfit suggestions
    NOTE: This is async because it calls external API
    """
    state["trace"].append("🌤️ Fetching weather data...")
    
    # Extract city from query if mentioned (simple approach)
    query = state["query"].lower()
    city = "Mumbai"  # Default
    
    # Simple city detection (can be enhanced)
    if "delhi" in query:
        city = "Delhi"
    elif "bangalore" in query:
        city = "Bangalore"
    elif "mumbai" in query:
        city = "Mumbai"
    
    # Get weather
    weather = await weather_service.get_current_weather(city)
    
    if not weather:
        state["answer"] = "Sorry, I couldn't fetch weather information right now. Please try again."
        state["blocks"] = []
        return state
    
    # Get outfit suggestion
    outfit_suggestion = weather_service.get_outfit_suggestion(
        weather["temp"],
        weather["condition"]
    )
    
    # Build response
    state["answer"] = f"**Current Weather in {weather['city']}**\n\n{outfit_suggestion}"
    
    # Build weather card block
    state["blocks"] = [
        {
            "type": "weather_card",
            "id": f"weather_{weather['city']}",
            "data": {
                "city": weather["city"],
                "temperature": weather["temp"],
                "condition": weather["condition"],
                "description": weather["description"],
                "humidity": weather["humidity"],
                "wind_speed": weather["wind_speed"],
                "icon": weather["icon"],
                "outfit_suggestion": outfit_suggestion
            }
        }
    ]
    
    state["sources"] = [{"source": "OpenWeatherMap API", "city": weather["city"]}]
    state["trace"].append(f"✅ Weather fetched: {weather['temp']}°C, {weather['condition']}")
    
    return state


def weather_handler_node(state: OrchestratorState) -> OrchestratorState:
    """
    Sync wrapper for weather handler
    LangGraph nodes must be sync, so we run async code with asyncio
    """
    return asyncio.run(weather_handler_async(state))


# ===== UPDATE EXISTING GREET_USER NODE =====

# Replace the existing greet_user function with:

def greet_user(state: OrchestratorState) -> OrchestratorState:
    """
    Simple greeting node - routes to enhanced greeting handler
    """
    return enhanced_greeting_node(state)
```

---

## 🔧 Step 4: Update Orchestrator (15 min)

### Modify `backend/orchestrator/orchestrator.py`

Find the section where nodes are added and update:

```python
def build_orchestrator():
    graph = StateGraph(OrchestratorState)

    # ===== ADD NODES =====
    
    # Phase 0: Simple Handlers (NEW)
    graph.add_node("enhanced_greeting", enhanced_greeting_node)
    graph.add_node("weather_handler", weather_handler_node)
    
    # Phase 1 & 2: New Tool-Based Nodes
    graph.add_node("detector", detector_node)
    graph.add_node("simple_query", simple_query_node)
    graph.add_node("planner", planner_node)
    graph.add_node("executor", executor_node)
    graph.add_node("aggregator", aggregator_node)
    
    # Legacy Single-Step Nodes (maintained for backward compatibility)
    graph.add_node("intent", intent_node)
    graph.add_node("greet", greet_user)  # Uses enhanced_greeting_node internally
    graph.add_node("rag", rag_node)
    graph.add_node("llm_fallback", llm_fallback_node)
```

Now update the routing logic in `route_after_intent` or wherever greeting is routed:

```python
# Find the executor_node or wherever routing happens
# Add this weather detection

def route_after_detector(state: OrchestratorState) -> str:
    """
    Route based on lightweight detection
    NEW: Add weather detection
    """
    lightweight = state.get("lightweight_detected")
    query = state["query"].lower()
    
    # Check for weather queries
    if any(word in query for word in ["weather", "temperature", "forecast", "cold", "hot", "rain"]):
        state["trace"].append("🌤️ Detected: Weather query")
        return "weather_handler"
    
    # Check for greetings
    if lightweight == "greeting":
        state["trace"].append("👋 Detected: Greeting")
        return "enhanced_greeting"
    
    # Continue with existing flow
    if lightweight == "faq":
        return "simple_query"
    
    return "planner"  # Default to planner for complex queries
```

**OR** if you want simpler integration, modify the `detector_node` directly:

```python
def detector_node(state: OrchestratorState) -> OrchestratorState:
    """
    Lightweight query detection
    Enhanced with weather detection
    """
    query = state["query"]
    
    # Check weather first (before other patterns)
    if any(word in query.lower() for word in ["weather", "temperature", "forecast", "outfit for today"]):
        state["lightweight_detected"] = "weather"
        state["query_complexity"] = "simple"
        state["trace"].append("Detected: Weather query")
        return state
    
    # Existing detection logic...
    category, confidence = detect_query_type(query)
    
    state["lightweight_detected"] = category
    # ... rest of existing code
```

Then update the graph edges to route weather:

```python
# In route_after_detector or wherever you route
def route_after_detector(state: OrchestratorState) -> str:
    lightweight = state.get("lightweight_detected")
    
    if lightweight == "weather":
        return "weather_handler"
    elif lightweight == "greeting":
        return "enhanced_greeting"
    elif lightweight == "faq":
        return "simple_query"
    else:
        return "planner"
```

---

## 🔧 Step 5: Environment Setup (2 min)

### Update `.env` file

Add:

```bash
# Weather API (Get free key from https://openweathermap.org/api)
OPENWEATHER_API_KEY=your_api_key_here
```

### Get Free API Key

1. Go to https://openweathermap.org/api
2. Sign up (free)
3. Navigate to API keys section
4. Copy your key
5. Add to `.env`

**Free Tier Limits:** 1,000 calls/day (plenty for testing)

---

## 🔧 Step 6: Install Dependencies (1 min)

Add to `requirements.txt`:

```txt
httpx  # For async HTTP requests
```

Then install:

```bash
pip install httpx
```

---

## 🧪 Testing

### Test 1: Greeting

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "question": "Hello!"
  }'
```

**Expected Response:**
```json
{
  "answer": "Hello! 👋 I'm your AI Fashion Assistant...",
  "blocks": [
    {
      "type": "markdown",
      "id": "greeting_123",
      "content": "Hello! 👋..."
    }
  ],
  "sources": []
}
```

### Test 2: Weather Query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "question": "What should I wear today?"
  }'
```

**Expected Response:**
```json
{
  "answer": "**Current Weather in Mumbai**\n\nIt's hot! Wear light, breathable cotton clothes...",
  "blocks": [
    {
      "type": "weather_card",
      "id": "weather_Mumbai",
      "data": {
        "city": "Mumbai",
        "temperature": 28,
        "condition": "Clear",
        "outfit_suggestion": "It's hot! Wear light..."
      }
    }
  ],
  "sources": [{"source": "OpenWeatherMap API", "city": "Mumbai"}]
}
```

### Test 3: From Frontend

Open frontend, type:
- "Hi!" → Should see friendly greeting
- "What should I wear today?" → Should see weather card with outfit suggestion
- "What's the weather in Delhi?" → Should see Delhi weather

---

## 🎨 Frontend Block Rendering

### Weather Card Block

The frontend needs to handle the `weather_card` block type. Create or update:

**`frontend/ui/src/blocks/WeatherCardBlock.tsx`** (if not exists)

```typescript
interface WeatherCardBlockProps {
  block: {
    id: string;
    type: "weather_card";
    data: {
      city: string;
      temperature: number;
      condition: string;
      description: string;
      humidity: number;
      wind_speed: number;
      icon: string;
      outfit_suggestion: string;
    };
  };
}

export function WeatherCardBlock({ block }: WeatherCardBlockProps) {
  const { data } = block;
  
  // Weather icon URL from OpenWeatherMap
  const iconUrl = `https://openweathermap.org/img/wn/${data.icon}@2x.png`;
  
  return (
    <div className="weather-card" style={{
      background: 'var(--color-bg-surface)',
      border: '1px solid var(--color-border-light)',
      borderRadius: '16px',
      padding: '20px',
      boxShadow: 'var(--shadow-md)'
    }}>
      {/* Weather Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '16px' }}>
        <img src={iconUrl} alt={data.condition} style={{ width: '64px', height: '64px' }} />
        <div>
          <h3 style={{ margin: 0, fontSize: '24px', fontFamily: 'var(--font-heading)' }}>
            {data.city}
          </h3>
          <p style={{ margin: 0, fontSize: '32px', fontWeight: 'bold', color: 'var(--color-accent)' }}>
            {data.temperature}°C
          </p>
        </div>
      </div>
      
      {/* Weather Details */}
      <div style={{ marginBottom: '16px' }}>
        <p style={{ margin: '4px 0', color: 'var(--color-text-secondary)' }}>
          <strong>Condition:</strong> {data.condition} - {data.description}
        </p>
        <p style={{ margin: '4px 0', color: 'var(--color-text-secondary)' }}>
          <strong>Humidity:</strong> {data.humidity}%
        </p>
        <p style={{ margin: '4px 0', color: 'var(--color-text-secondary)' }}>
          <strong>Wind:</strong> {data.wind_speed} m/s
        </p>
      </div>
      
      {/* Outfit Suggestion */}
      <div style={{
        background: 'var(--gradient-accent)',
        color: 'white',
        padding: '12px 16px',
        borderRadius: '12px'
      }}>
        <p style={{ margin: 0, fontWeight: '500' }}>
          👗 Outfit Suggestion
        </p>
        <p style={{ margin: '8px 0 0 0', fontSize: '14px' }}>
          {data.outfit_suggestion}
        </p>
      </div>
    </div>
  );
}
```

**Then register in `frontend/ui/src/components/MessageBubble.tsx`:**

```typescript
import { WeatherCardBlock } from '../blocks/WeatherCardBlock';

// In renderBlock function:
function renderBlock(block: any) {
  switch (block.type) {
    case "weather_card":
      return <WeatherCardBlock block={block} />;
    // ... other cases
  }
}
```

---

## 📊 What You'll See

### Greeting Flow
```
User: "Hello!"
    ↓
[Detector] → "greeting"
    ↓
[Enhanced Greeting Node]
    ↓
Response: Friendly greeting message
Block: Simple markdown block
```

### Weather Flow
```
User: "What should I wear today?"
    ↓
[Detector] → "weather"
    ↓
[Weather Handler]
  ├→ Call OpenWeatherMap API
  ├→ Get current weather
  └→ Generate outfit suggestion
    ↓
Response: Weather + outfit advice
Block: Weather card with temp, condition, suggestion
```

---

## 🎯 Success Criteria

✅ Greeting responses are friendly and contextual  
✅ Weather card displays correctly in UI  
✅ Outfit suggestions change based on temperature  
✅ No database or auth needed  
✅ Fast response (< 2 seconds)  
✅ Works with mock data if API key not set  

---

## 🚀 Next Steps (After UI Validation)

Once you're happy with how these look in the UI:

### Phase 1: Google Auth Integration
```
1. Add FastAPI-Users with Google OAuth
2. Store user preferences in PostgreSQL
3. User-specific wardrobe data
4. Google Photos MCP integration for wardrobe uploads
```

### Phase 2: Real Wardrobe Features
```
1. PostgreSQL wardrobe schema
2. Upload wardrobe items
3. Real outfit suggestions from user's clothes
4. Color matching from actual wardrobe
```

---

## 🐛 Troubleshooting

### Issue: Weather API returns 401
**Solution:** Check your API key in `.env`

### Issue: Weather block not rendering
**Solution:** Ensure WeatherCardBlock is registered in MessageBubble.tsx

### Issue: "httpx not found"
**Solution:** Run `pip install httpx`

### Issue: Greeting not detected
**Solution:** Check detector patterns in detector_node

---

## 📝 Quick Reference

### Weather Service API
```python
from services.weather_service import weather_service

# Get weather
weather = await weather_service.get_current_weather("Mumbai")

# Get outfit suggestion
suggestion = weather_service.get_outfit_suggestion(temp=28, condition="Clear")
```

### Block Types
```python
# Greeting block
{
  "type": "markdown",
  "id": "greeting_123",
  "content": "Hello! 👋"
}

# Weather block
{
  "type": "weather_card",
  "id": "weather_Mumbai",
  "data": {
    "city": "Mumbai",
    "temperature": 28,
    "condition": "Clear",
    "outfit_suggestion": "..."
  }
}
```

---

**Estimated Time:** 2-3 hours total  
**Complexity:** Low  
**Next:** Validate UI, then proceed with Google Auth  

**Ready to implement?** Start with Step 1 (Weather Service) and work through sequentially. Test each step before moving to the next.
