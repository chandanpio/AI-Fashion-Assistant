# Phase 3: Backend Fashion Intent Alignment

**Date**: April 16, 2026  
**Purpose**: Define backend requirements for fashion-specific components  
**Status**: Planning & Implementation Required

---

## 🎯 Overview

To support the new fashion-specific UI components (Wardrobe Grid, Outfit Builder, Weather Cards), the backend orchestrator must:
1. Detect fashion-specific intents
2. Return structured data (not just markdown)
3. Provide fashion-specific metadata

---

## 📋 Required Backend Changes

### 1. Intent Detection Enhancement

**File**: `backend/orchestrator/detector.py`

**Add New Intent Patterns**:

```python
FASHION_INTENT_PATTERNS = {
    'wardrobe': [
        r'wardrobe|clothes|clothing items|what.*wearing',
        r'show.*outfits|my.*clothes|items.*have',
        r'clothing.*inventory|full.*wardrobe'
    ],
    'outfit': [
        r'outfit.*suggest|suggest.*outfit|outfit.*recommend',
        r'what.*wear.*to|what.*should.*wear',
        r'mix.*match|build.*outfit|create.*look'
    ],
    'weather': [
        r'weather.*outfit|dress.*for.*weather',
        r'what.*wear.*weather|weather.*appropriate',
        r'temperature.*outfit|rain.*outfit'
    ],
    'laundry': [
        r'laundry|need.*wash|dirty.*clothes',
        r'clean.*items|washing.*schedule'
    ],
    'missing': [
        r'missing.*items|need.*buy|shopping.*list',
        r'dont.*have|missing.*from|gaps.*wardrobe'
    ],
    'color': [
        r'color.*match|color.*harmony|colors.*go',
        r'match.*colors|color.*coordination'
    ]
}

def detect_fashion_intent(question: str) -> str:
    """Detect fashion-specific intent from question."""
    question_lower = question.lower()
    
    for intent, patterns in FASHION_INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, question_lower):
                return intent
    
    return 'general'  # fallback
```

---

### 2. Structured Response Format

**File**: `backend/orchestrator/state.py`

**Update OrchestratorState**:

```python
from typing import TypedDict, List, Optional

class FashionItem(TypedDict):
    """Single clothing/fashion item"""
    id: str
    name: str
    category: str  # 'dress', 'shirt', 'pants', 'shoes', etc.
    color: str
    image_url: Optional[str]
    occasion: List[str]  # ['casual', 'formal', 'sport']
    season: List[str]  # ['spring', 'summer', 'fall', 'winter']
    status: str  # 'available', 'in_laundry', 'missing'
    last_worn: Optional[str]  # ISO date string
    metadata: dict  # flexible for extras

class OutfitSuggestion(TypedDict):
    """Outfit combination suggestion"""
    id: str
    name: str
    items: List[str]  # item IDs
    occasion: str
    weather_suitable: List[str]  # ['sunny', 'rainy', 'cold']
    confidence: float
    reason: str

class WeatherInfo(TypedDict):
    """Weather information for outfit planning"""
    location: str
    temperature: float
    condition: str  # 'sunny', 'rainy', 'cloudy', 'snowy'
    humidity: float
    wind_speed: float
    forecast_days: List[dict]

class OrchestratorState(TypedDict):
    # ... existing fields ...
    
    # Fashion-specific fields
    fashion_intent: Optional[str]
    wardrobe_items: List[FashionItem]
    outfit_suggestions: List[OutfitSuggestion]
    weather_info: Optional[WeatherInfo]
    missing_items: List[dict]
    color_palette: Optional[dict]
```

---

### 3. Response Block Types

**File**: `backend/orchestrator/ui/builder.py` (or new file)

**Add Fashion Block Builders**:

```python
def build_wardrobe_grid_block(items: List[FashionItem]) -> dict:
    """Build wardrobe grid block"""
    return {
        'type': 'wardrobe_grid',
        'items': items,
        'filters': ['category', 'color', 'occasion', 'season', 'status'],
        'view_mode': 'grid',  # 'grid' or 'list'
        'total_count': len(items)
    }

def build_outfit_builder_block(suggestions: List[OutfitSuggestion], items: List[FashionItem]) -> dict:
    """Build outfit builder block"""
    return {
        'type': 'outfit_builder',
        'suggestions': suggestions,
        'available_items': items,
        'interaction': 'drag_drop'  # or 'select'
    }

def build_weather_card_block(weather: WeatherInfo, recommended_items: List[str]) -> dict:
    """Build weather-based outfit card"""
    return {
        'type': 'weather_card',
        'weather': weather,
        'recommended_items': recommended_items,
        'forecast_days': weather.get('forecast_days', [])
    }

def build_laundry_planner_block(items: List[FashionItem]) -> dict:
    """Build laundry planning block"""
    in_laundry = [item for item in items if item['status'] == 'in_laundry']
    dirty = [item for item in items if item['status'] == 'dirty']
    
    return {
        'type': 'laundry_planner',
        'in_laundry': in_laundry,
        'needs_washing': dirty,
        'schedule': []  # optional: washing schedule
    }

def build_missing_items_block(missing: List[dict]) -> dict:
    """Build missing items/shopping list block"""
    return {
        'type': 'missing_items',
        'items': missing,
        'priority': 'high',  # 'high', 'medium', 'low'
        'total_cost_estimate': sum(item.get('estimated_cost', 0) for item in missing)
    }

def build_color_match_block(palette: dict, items: List[FashionItem]) -> dict:
    """Build color matching visualization"""
    return {
        'type': 'color_match',
        'primary_colors': palette.get('primary', []),
        'complementary': palette.get('complementary', []),
        'matching_items': items
    }
```

---

### 4. Updated Orchestrator Node

**File**: `backend/orchestrator/nodes.py`

**Add Fashion Response Node**:

```python
def fashion_response_node(state: OrchestratorState) -> OrchestratorState:
    """Generate fashion-specific response with structured blocks"""
    fashion_intent = state.get('fashion_intent', 'general')
    
    blocks = []
    
    if fashion_intent == 'wardrobe':
        # Mock data for now - replace with actual data source
        wardrobe_items = get_wardrobe_items(user_id=state.get('user_id'))
        blocks.append(build_wardrobe_grid_block(wardrobe_items))
        
    elif fashion_intent == 'outfit':
        items = get_wardrobe_items(user_id=state.get('user_id'))
        suggestions = generate_outfit_suggestions(items, state['question'])
        blocks.append(build_outfit_builder_block(suggestions, items))
        
    elif fashion_intent == 'weather':
        weather = get_weather_info(location=state.get('location', 'default'))
        recommended = recommend_items_for_weather(weather)
        blocks.append(build_weather_card_block(weather, recommended))
        
    elif fashion_intent == 'laundry':
        items = get_wardrobe_items(user_id=state.get('user_id'))
        blocks.append(build_laundry_planner_block(items))
        
    elif fashion_intent == 'missing':
        missing = analyze_wardrobe_gaps(state.get('wardrobe_items', []))
        blocks.append(build_missing_items_block(missing))
        
    elif fashion_intent == 'color':
        items = get_wardrobe_items(user_id=state.get('user_id'))
        palette = analyze_color_harmony(items)
        blocks.append(build_color_match_block(palette, items))
    
    # Add markdown explanation as well
    blocks.insert(0, {
        'type': 'markdown',
        'content': state.get('answer', '')
    })
    
    return {
        **state,
        'blocks': blocks
    }
```

---

### 5. API Response Format

**File**: `backend/api/schemas.py`

**Update QueryResponse**:

```python
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class QueryResponse(BaseModel):
    answer: str
    detected_intent: Optional[str] = None
    fashion_intent: Optional[str] = None  # NEW
    sources: List[Dict[str, Any]] = []
    blocks: List[Dict[str, Any]] = []  # Structured blocks
    confidence: Optional[float] = None
    reasoning: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Here's your wardrobe...",
                "detected_intent": "card",
                "fashion_intent": "wardrobe",
                "sources": [],
                "blocks": [
                    {
                        "type": "wardrobe_grid",
                        "items": [
                            {
                                "id": "1",
                                "name": "Blue Dress",
                                "category": "dress",
                                "color": "#0066CC",
                                "image_url": "/images/dress1.jpg",
                                "occasion": ["formal", "casual"],
                                "season": ["spring", "summer"],
                                "status": "available"
                            }
                        ],
                        "filters": ["category", "color"],
                        "total_count": 1
                    }
                ]
            }
        }
```

---

## 🗃️ Data Source Integration

### Mock Data (for development)

**Create**: `backend/data/fashion_mock_data.py`

```python
"""Mock fashion data for development and testing"""

MOCK_WARDROBE_ITEMS = [
    {
        "id": "1",
        "name": "Navy Blue Blazer",
        "category": "jacket",
        "color": "#000080",
        "image_url": "/images/blazer1.jpg",
        "occasion": ["formal", "business"],
        "season": ["fall", "winter", "spring"],
        "status": "available",
        "last_worn": "2026-04-10",
        "metadata": {"brand": "Hugo Boss", "size": "M"}
    },
    {
        "id": "2",
        "name": "White Cotton Shirt",
        "category": "shirt",
        "color": "#FFFFFF",
        "image_url": "/images/shirt1.jpg",
        "occasion": ["formal", "casual", "business"],
        "season": ["all"],
        "status": "available",
        "last_worn": "2026-04-15",
        "metadata": {"brand": "Brooks Brothers", "size": "M"}
    },
    # ... more items
]

MOCK_OUTFIT_SUGGESTIONS = [
    {
        "id": "outfit1",
        "name": "Business Casual",
        "items": ["1", "2", "3"],  # item IDs
        "occasion": "business",
        "weather_suitable": ["sunny", "cloudy"],
        "confidence": 0.92,
        "reason": "Classic combination for professional settings"
    }
]

def get_mock_wardrobe():
    return MOCK_WARDROBE_ITEMS

def get_mock_outfits():
    return MOCK_OUTFIT_SUGGESTIONS
```

### Real Data Integration (Future)

Options for storing wardrobe data:
1. **Database**: PostgreSQL with user_wardrobe table
2. **Vector Store**: Store items with embeddings for semantic search
3. **File System**: JSON files per user (simple MVP)
4. **Cloud Storage**: S3/Azure Blob for images

---

## 🔄 Integration Flow

### Example: Wardrobe Query

```
User: "Show me my wardrobe"
    ↓
1. Detector: fashion_intent = "wardrobe"
    ↓
2. Retrieve: Get user's wardrobe items from data source
    ↓
3. Build Blocks: create wardrobe_grid block
    ↓
4. API Response:
{
  "answer": "Here's your complete wardrobe collection...",
  "detected_intent": "card",
  "fashion_intent": "wardrobe",
  "blocks": [
    {
      "type": "wardrobe_grid",
      "items": [...],
      "filters": ["category", "color"],
      "total_count": 45
    }
  ]
}
    ↓
5. Frontend: ResponseRenderer routes to WardrobeGridBlock
    ↓
6. Render: Beautiful grid with filters
```

---

## ✅ Implementation Checklist

### Backend Developer Tasks

- [ ] Update `detector.py` with fashion intent patterns
- [ ] Add fashion types to `state.py` (FashionItem, OutfitSuggestion, etc.)
- [ ] Create `fashion_mock_data.py` with sample data
- [ ] Add fashion block builders to `ui/builder.py`
- [ ] Create `fashion_response_node` in `nodes.py`
- [ ] Update `orchestrator.py` to route fashion intents
- [ ] Update API schemas in `schemas.py`
- [ ] Test with Postman/cURL
- [ ] Document API examples

### Frontend Developer Tasks (Next)

- [ ] Define TypeScript types matching backend
- [ ] Create WardrobeGridBlock component
- [ ] Create OutfitBuilderBlock component
- [ ] Create WeatherCardBlock component
- [ ] Update BlockRenderer to handle new types
- [ ] Test with mock responses
- [ ] Style with design tokens
- [ ] Add interactive features (filters, drag-drop)

---

## 🧪 Testing

### Sample API Requests

```bash
# Test wardrobe intent
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Show me my wardrobe",
    "user_id": "test_user"
  }'

# Test outfit suggestion
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Suggest an outfit for a business meeting",
    "user_id": "test_user"
  }'

# Test weather outfit
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What should I wear today given the weather?",
    "location": "San Francisco",
    "user_id": "test_user"
  }'
```

---

## 📝 Notes

1. **Data Persistence**: Decide on storage strategy before implementing real data
2. **Image Handling**: Plan for image upload, storage, and CDN integration
3. **User Auth**: Fashion data is user-specific - need user ID in requests
4. **Weather API**: Integrate OpenWeatherMap or similar for real weather data
5. **Performance**: Cache wardrobe data to avoid repeated DB queries

---

**Next Step**: Backend team implements fashion intent detection and mock data responses, then frontend can build the UI components.

**Estimated Backend Effort**: 1-2 days for basic implementation with mock data  
**Estimated Frontend Effort**: 3-5 days for all fashion components (after backend ready)
