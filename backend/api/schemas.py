from pydantic import BaseModel, Field
from typing import Any, Optional


class QueryRequest(BaseModel):
    user_id: str | None = None
    question: str = Field(..., min_length=2)
    top_k: int = Field(default=5, ge=1, le=20)


class SourceInfo(BaseModel):
    source: str
    page: int | str | None = None


class QueryResponse(BaseModel):
    answer: str  # Plain markdown - frontend handles rendering
    sources: list[SourceInfo]
    detected_intent: Optional[str] = None  # "card", "visual", "comparison", etc.
    data_type: Optional[str] = None  # "weather", "calculation", etc.
    _weather_data: Optional[dict] = None  # Weather JSON for WeatherCard rendering
    _forecast_days: Optional[list] = None  # 7-day forecast data
    # Remove: blocks (move to frontend)
    # Frontend will handle all UI component generation from intent + content


class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    size: int
    message: str


class ImageUploadResponse(BaseModel):
    id: str
    filename: str
    url: str
    message: str

