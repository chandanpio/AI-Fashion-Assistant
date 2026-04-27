"""
Standardized Response Format Schemas

Defines all content types that can be returned to frontend.
Each intent type has its own structured schema.
"""

from typing import Optional, List, Dict, Literal, Any
from pydantic import BaseModel, Field


# ===== WEATHER CONTENT TYPE =====

class CurrentWeather(BaseModel):
    temperature: float = Field(..., description="Current temperature in Celsius")
    feels_like: Optional[float] = Field(None, description="Feels like temperature")
    condition: str = Field(..., description="Weather condition: sunny, rainy, cloudy, etc")
    humidity: int = Field(..., description="Humidity percentage 0-100")
    wind_speed: float = Field(..., description="Wind speed in km/h")
    visibility: Optional[float] = Field(None, description="Visibility in km")
    pressure: Optional[int] = Field(None, description="Atmospheric pressure in hPa")
    uvi: Optional[float] = Field(None, description="UV index")


class ForecastDay(BaseModel):
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    high: float = Field(..., description="High temperature")
    low: float = Field(..., description="Low temperature")
    condition: str = Field(..., description="Weather condition")
    precipitation: float = Field(default=0, description="Precipitation probability 0-100")
    wind_speed: float = Field(..., description="Wind speed in km/h")


class OutfitSuggestion(BaseModel):
    items: List[str] = Field(..., description="Recommended clothing items")
    reason: str = Field(..., description="Why these items are recommended")


class WeatherData(BaseModel):
    type: Literal["weather"] = "weather"
    location: str = Field(..., description="Location name")
    current: CurrentWeather = Field(..., description="Current weather info")
    forecast: List[ForecastDay] = Field(default_factory=list, description="7-day forecast")
    outfit_suggestion: OutfitSuggestion = Field(..., description="Outfit recommendation")


# ===== TABLE/COMPARISON CONTENT TYPE =====

class TableRow(BaseModel):
    """Flexible row structure - can have dynamic columns"""
    feature: Optional[str] = None
    items: Dict[str, str] = Field(default_factory=dict, description="Column header -> value mapping")
    
    class Config:
        extra = "allow"  # Allow additional fields


class TableData(BaseModel):
    type: Literal["table"] = "table"
    title: Optional[str] = None
    headers: List[str] = Field(..., description="Column headers")
    rows: List[Dict[str, str]] = Field(..., description="Table rows with flexible columns")
    insights: List[str] = Field(default_factory=list, description="Key takeaways from comparison")
    summary: Optional[str] = Field(None, description="Summary sentence")


# ===== CALCULATION CONTENT TYPE =====

class CalculationStep(BaseModel):
    step: int = Field(..., description="Step number")
    description: str = Field(..., description="What this step does")
    value: Any = Field(..., description="Value or result of this step")
    unit: Optional[str] = Field(None, description="Unit of measurement")


class CalculationResult(BaseModel):
    total: float = Field(..., description="Final result")
    unit: Optional[str] = Field(None, description="Unit of result")
    currency: Optional[str] = Field(None, description="Currency if applicable")
    breakdown: Optional[Dict[str, float]] = Field(None, description="Breakdown by category")


class CalculationData(BaseModel):
    type: Literal["calculation"] = "calculation"
    expression: str = Field(..., description="The calculation expression")
    steps: List[CalculationStep] = Field(default_factory=list, description="Step-by-step breakdown")
    result: CalculationResult = Field(..., description="Final result with details")


# ===== PRODUCT LIST CONTENT TYPE =====

class ProductPrice(BaseModel):
    amount: float
    currency: str = "USD"


class Product(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    price: ProductPrice
    image: Optional[str] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    reviews: Optional[int] = None
    url: Optional[str] = None
    in_stock: Optional[bool] = True
    tags: List[str] = Field(default_factory=list)
    size_availability: List[str] = Field(default_factory=list)
    colors: List[str] = Field(default_factory=list)
    material: Optional[str] = None
    care_instructions: Optional[str] = None
    
    class Config:
        extra = "allow"  # Allow additional fields per product


class ProductFilters(BaseModel):
    price_range: Optional[List[float]] = None
    season: Optional[str] = None
    material: Optional[List[str]] = None
    brand: Optional[List[str]] = None
    
    class Config:
        extra = "allow"


class ProductListData(BaseModel):
    type: Literal["product_list"] = "product_list"
    category: str = Field(..., description="Product category")
    products: List[Product] = Field(..., description="List of products")
    filters_applied: Optional[ProductFilters] = None
    total_count: Optional[int] = None
    showing_count: Optional[int] = None


# ===== IMAGE GALLERY CONTENT TYPE =====

class OutfitDetails(BaseModel):
    top: Optional[str] = None
    bottom: Optional[str] = None
    accessories: List[str] = Field(default_factory=list)
    
    class Config:
        extra = "allow"


class GalleryImage(BaseModel):
    id: str
    url: str
    caption: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    outfit_details: Optional[OutfitDetails] = None


class ImageGalleryData(BaseModel):
    type: Literal["image_gallery"] = "image_gallery"
    title: Optional[str] = None
    description: Optional[str] = None
    images: List[GalleryImage] = Field(..., description="Gallery images")


# ===== PROCESS/GUIDE CONTENT TYPE =====

class ProcessStep(BaseModel):
    step_number: int
    title: str
    description: str
    duration: Optional[str] = None
    image: Optional[str] = None
    tips: List[str] = Field(default_factory=list)
    
    class Config:
        extra = "allow"


class ProcessData(BaseModel):
    type: Literal["process"] = "process"
    title: str = Field(..., description="Process title")
    steps: List[ProcessStep] = Field(..., description="Step-by-step guide")
    difficulty: Optional[str] = Field(None, description="beginner, intermediate, advanced")
    duration_total: Optional[str] = Field(None, description="Total duration")


# ===== MARKDOWN CONTENT TYPE (FALLBACK) =====

class MarkdownData(BaseModel):
    type: Literal["markdown"] = "markdown"
    content: str = Field(..., description="Markdown formatted content")


# ===== FACTUAL CONTENT TYPE =====

class FactualData(BaseModel):
    type: Literal["factual"] = "factual"
    question: Optional[str] = None
    answer: str
    key_points: List[str] = Field(default_factory=list)


# ===== UNIFIED CONTENT DATA =====

class ContentData(BaseModel):
    """Container for all possible content types - only one is populated per response"""
    weather: Optional[WeatherData] = None
    table: Optional[TableData] = None
    calculation: Optional[CalculationData] = None
    product_list: Optional[ProductListData] = None
    image_gallery: Optional[ImageGalleryData] = None
    process: Optional[ProcessData] = None
    markdown: Optional[MarkdownData] = None
    factual: Optional[FactualData] = None


# ===== SOURCE ATTRIBUTION =====

class Source(BaseModel):
    source: str = Field(..., description="Source name (e.g., 'Documents', 'Web', 'Weather API')")
    document: Optional[str] = None
    page: Optional[int] = None
    excerpt: Optional[str] = None
    tool: Optional[str] = None
    count: Optional[int] = None


# ===== RESPONSE METADATA =====

class ResponseMetadata(BaseModel):
    confidence: float = Field(default=0.0, ge=0, le=1, description="Answer confidence 0-1")
    response_time_ms: int = Field(..., description="Total response time in milliseconds")
    used_tools: List[str] = Field(default_factory=list, description="Tools used to generate answer")
    iterations: int = Field(default=0, description="Number of planning iterations")
    execution_type: Optional[str] = None  # simple or complex
    streaming: bool = Field(default=False, description="If response was streamed")


# ===== FINAL ORCHESTRATOR RESPONSE =====

class OrchestratorResponse(BaseModel):
    """Unified response format for all queries"""
    answer: str = Field(..., description="Human-readable answer (markdown formatted)")
    detected_intent: str = Field(..., description="Detected intent: weather, comparison, calculation, etc")
    content_data: ContentData = Field(default_factory=ContentData, description="Structured data per intent")
    sources: List[Source] = Field(default_factory=list, description="Source attribution")
    metadata: ResponseMetadata = Field(..., description="Response metadata")
    trace: List[str] = Field(default_factory=list, description="Processing trace for debugging")
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "# Comparison Results\n\nHere are the top winter coats...",
                "detected_intent": "comparison",
                "content_data": {
                    "table": {
                        "type": "table",
                        "title": "Winter Coats",
                        "headers": ["Feature", "Wool", "Leather"],
                        "rows": [{"feature": "Warmth", "Wool": "Excellent", "Leather": "Good"}]
                    }
                },
                "sources": [{"source": "Documents", "page": 5}],
                "metadata": {
                    "confidence": 0.92,
                    "response_time_ms": 4500,
                    "used_tools": ["rag_search", "comparison"]
                }
            }
        }
