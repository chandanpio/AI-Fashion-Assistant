"""
Frontend UI Rendering Architecture
- Minimal Data from Backend
- Declarative UI Rendering

Backend sends:
1. answer: str (markdown text for display)
2. data_type: str (indicates what to render)
3. _weather_data: dict (for weather type)
4. other specific data objects

Frontend decides HOW to render based on data_type
"""

# Example Response for Weather Query

response = {
    # User-facing answer (text)
    "answer": "The weather in Odisha is currently cloudy with temperatures around 29°C...",
    
    # Signal to frontend: "weather" means render WeatherCard
    "data_type": "weather",
    
    # Raw JSON data - frontend uses this to build the card
    "_weather_data": {
        "city": "Odisha",
        "temp": 29,
        "feels_like": 30,
        "temp_min": 25,
        "temp_max": 32,
        "condition": "Clouds",
        "description": "overcast clouds",
        "humidity": 53,
        "wind_speed": 2.61,
        "visibility": 10.0,
        "pressure": 1013,
        "clouds": 75,
        "icon": "04d"
    },
    
    # Other standard fields
    "sources": [...],
    "blocks": [...]  # Still used for other content types
}

# Frontend Handler Example (React/TypeScript)

export function ChatMessage({ response }) {
    return (
        <div>
            {/* Main Answer */}
            <MarkdownBlock content={response.answer} />
            
            {/* Conditional rendering based on data_type */}
            {response.data_type === "weather" && (
                <WeatherCard data={response._weather_data} />
            )}
            
            {response.data_type === "comparison" && (
                <ComparisonTable data={response._comparison_data} />
            )}
            
            {/* Default blocks for other content */}
            {!response.data_type && response.blocks?.map(block => (
                <BlockRenderer block={block} key={block.id} />
            ))}
            
            {/* Sources */}
            {response.sources?.length > 0 && (
                <SourcesBlock sources={response.sources} />
            )}
        </div>
    )
}

# Benefits of This Architecture

✅ Lightweight: Backend sends only necessary data
✅ Fast: No complex block generation in backend
✅ Flexible: Frontend can style/layout however it wants
✅ Scalable: Add new data types without backend changes
✅ Clean separation: Backend = data, Frontend = rendering

# Implementation Steps for Frontend

1. Add WeatherCard component:
   - Accepts _weather_data object
   - Renders temperature, condition, humidity, etc.
   - Uses proper weather icons
   - Responsive design for mobile

2. Add data_type detection in ChatMessage:
   - Check response.data_type
   - Render appropriate component
   - Fallback to generic blocks

3. Example WeatherCard:
   ```tsx
   export function WeatherCard({ data }) {
       return (
           <div className="weather-card">
               <div className="temp-display">
                   {data.temp}°C
                   <span className="feels-like">Feels {data.feels_like}°C</span>
               </div>
               <div className="condition">{data.condition}</div>
               <div className="details">
                   <span>💧 {data.humidity}%</span>
                   <span>💨 {data.wind_speed} m/s</span>
                   <span>👁️ {data.visibility} km</span>
               </div>
           </div>
       )
   }
   ```

# Data Types Being Implemented

1. ✅ weather - WeatherCard
2. comparison - ComparisonTable
3. visual - Mermaid diagrams
4. table - DataTable
5. (Add more as needed)

# Next Steps

- Frontend: Build WeatherCard component with _weather_data
- Test: "What's the weather in Balasore?"
- Expand: Add more data_type handlers for other features
