"""
Block Type Definitions for Generative UI

Defines all 15+ block types that can be rendered by frontend.
These work alongside the block_generator.py implementation.
"""

from typing import Any, List, Optional, TypedDict


# ============ LEGACY BLOCKS (Phase 1-2) ============

class TextBlock(TypedDict, total=False):
    """Plain text block"""
    type: str            # "text"
    id: str
    text: str
    size: str


class ReasoningBlock(TypedDict, total=False):
    """Execution trace/reasoning"""
    type: str            # "reasoning"
    id: str
    steps: List[str]


class SourcesBlock(TypedDict, total=False):
    """Document references"""
    type: str            # "sources"
    id: str
    items: List[dict]


class ConfidenceBlock(TypedDict, total=False):
    """Confidence score"""
    type: str            # "confidence"
    id: str
    score: float


# ============ NEW BLOCKS (Phase 3) ============

class MarkdownBlock(TypedDict, total=False):
    """Rich formatted text with markdown"""
    type: str            # "markdown"
    id: str
    content: str
    syntax_highlighting: bool


class ImageBlock(TypedDict, total=False):
    """Single image with optional zoom"""
    type: str            # "image"
    id: str
    src: str
    alt: str
    caption: str
    width: int
    height: int
    zoom: bool


class ImageGalleryBlock(TypedDict, total=False):
    """Multiple images in grid or carousel"""
    type: str            # "image_gallery"
    id: str
    images: List[dict]   # [{src, alt, caption}, ...]
    layout: str          # "grid" or "carousel"
    columns: int


class TableBlock(TypedDict, total=False):
    """Sortable, filterable table"""
    type: str            # "table"
    id: str
    headers: List[str]
    rows: List[List[str]]
    sortable: bool
    filterable: bool


class ChartBlock(TypedDict, total=False):
    """Interactive data visualization"""
    type: str            # "chart"
    id: str
    chart_type: str      # "bar", "line", "pie", "area"
    data: List[dict]
    title: str
    x_axis: str
    y_axis: str
    colors: List[str]


class CodeBlock(TypedDict, total=False):
    """Syntax-highlighted code"""
    type: str            # "code"
    id: str
    language: str
    code: str
    filename: str
    copy_button: bool
    line_numbers: bool


class CardBlock(TypedDict, total=False):
    """Rich metadata card"""
    type: str            # "card"
    id: str
    title: str
    subtitle: str
    description: str
    image: str
    metadata: dict
    actions: List[dict]


class TimelineBlock(TypedDict, total=False):
    """Step-by-step visual process"""
    type: str            # "timeline"
    id: str
    steps: List[dict]    # [{title, description, status, icon}, ...]
    direction: str       # "vertical" or "horizontal"


class ComparisonBlock(TypedDict, total=False):
    """Side-by-side comparison"""
    type: str            # "comparison"
    id: str
    left: dict           # {title, items}
    right: dict          # {title, items}
    highlight_differences: bool


class QuoteBlock(TypedDict, total=False):
    """Highlighted quote or insight"""
    type: str            # "quote"
    id: str
    text: str
    author: str
    background_color: str


class PlaylistBlock(TypedDict, total=False):
    """List of related items/links"""
    type: str            # "playlist"
    id: str
    title: str
    items: List[dict]    # [{title, description, url}, ...]


class AlertBlock(TypedDict, total=False):
    """Callout box"""
    type: str            # "alert"
    id: str
    message: str
    level: str           # "info", "warning", "error", "success"
    title: str


class DividerBlock(TypedDict, total=False):
    """Visual separator"""
    type: str            # "divider"
    id: str
    style: str           # "solid", "dashed", "dotted"
    color: str


class SourcesDetailedBlock(TypedDict, total=False):
    """Sources with preview snippets"""
    type: str            # "sources_detailed"
    id: str
    items: List[dict]    # [{source, page, preview, relevance_score}, ...]
    show_preview: bool


class MermaidBlock(TypedDict, total=False):
    """Mermaid diagram visualization (flowcharts, graphs, timelines)"""
    type: str            # "mermaid"
    id: str
    code: str            # Mermaid diagram syntax
    title: Optional[str] # Optional diagram title


# ============ UNION TYPE ============

UIBlock = (
    TextBlock | MarkdownBlock | ImageBlock | ImageGalleryBlock | TableBlock |
    ChartBlock | CodeBlock | CardBlock | TimelineBlock | ComparisonBlock |
    QuoteBlock | PlaylistBlock | AlertBlock | DividerBlock |
    SourcesBlock | SourcesDetailedBlock |
    ReasoningBlock | ConfidenceBlock | MermaidBlock
)
