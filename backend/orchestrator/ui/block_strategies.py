"""
Block Strategy Selection

Maps query intent to optimal block type combinations.
Determines which blocks to generate for each query type.
"""

from typing import List, Dict


BLOCK_STRATEGIES: Dict[str, List[str]] = {
    "greeting": [
        "text",  # Simple response
    ],
    "card": [
        "card",           # Fast card view rendering 🚀
        "sources",        # References
    ],
    "comparison": [
        "markdown",       # Rich formatted comparison text (main content)
        "table",          # Detailed metrics/comparison table
        "sources",        # References
    ],
    "visual": [
        "mermaid",        # Diagrams (flowcharts, graphs, architecture)
        "mermaid",        # Diagrams (flowcharts, graphs, architecture)
        "image_gallery",  # Multiple images
        "sources",        # Citations
    ],
    "process": [
        "timeline",       # Step-by-step visual
        "markdown",       # Detailed explanation
        "code",          # Code examples if applicable
        "sources",        # Documentation
    ],
    "calculation": [
        "markdown",       # Result and explanation
        "code",          # Show formula/calculation
    ],
    "data": [
        "markdown",      # Summary and intro
        "table",         # Structured data
        "card",          # Individual data items
        "sources",        # Data sources
    ],
    "analytics": [
        "markdown",      # Analysis intro/summary
        "chart",         # Interactive chart
        "table",         # Detailed breakdown
        "sources",        # Financial docs
    ],
    "explanation": [
        "markdown",      # Rich formatted text
        "code",         # Code examples
        "quote",        # Key insights
        "sources",       # References
    ],
}


def get_block_strategy(intent: str) -> List[str]:
    """
    Get list of block types for a query intent.
    
    Args:
        intent: Intent type (greeting, comparison, visual, etc.)
        
    Returns:
        List of block type names to generate
    """
    return BLOCK_STRATEGIES.get(intent, BLOCK_STRATEGIES["explanation"])


def merge_strategies(*intents: str) -> List[str]:
    """
    Merge multiple intent strategies and deduplicate.
    Useful when query has multiple intents.
    
    Args:
        intents: One or more intent types
        
    Returns:
        Deduplicated list of block types
    """
    merged = []
    seen = set()
    
    for intent in intents:
        for block_type in get_block_strategy(intent):
            if block_type not in seen:
                merged.append(block_type)
                seen.add(block_type)
    
    return merged


def get_block_config(block_type: str) -> dict:
    """
    Get configuration for a specific block type.
    Useful for generator to know what data it needs.
    
    Args:
        block_type: Type of block (markdown, chart, table, etc.)
        
    Returns:
        Config dict with requirements
    """
    configs = {
        "text": {
            "required_fields": ["text"],
            "optional_fields": ["size"],
            "purpose": "Plain text response",
        },
        "markdown": {
            "required_fields": ["content"],
            "optional_fields": ["syntax_highlighting"],
            "purpose": "Rich formatted text with markdown",
        },
        "image": {
            "required_fields": ["src", "alt"],
            "optional_fields": ["caption", "width", "height", "zoom"],
            "purpose": "Single image with optional caption",
        },
        "image_gallery": {
            "required_fields": ["images"],
            "optional_fields": ["layout", "columns"],
            "purpose": "Multiple images in grid or carousel",
        },
        "table": {
            "required_fields": ["headers", "rows"],
            "optional_fields": ["sortable", "filterable"],
            "purpose": "Structured tabular data",
        },
        "chart": {
            "required_fields": ["chart_type", "data"],
            "optional_fields": ["title", "x_axis", "y_axis", "colors"],
            "purpose": "Interactive data visualization (bar/line/pie)",
        },
        "code": {
            "required_fields": ["language", "code"],
            "optional_fields": ["filename", "copy_button", "line_numbers"],
            "purpose": "Syntax-highlighted code snippets",
        },
        "card": {
            "required_fields": ["title"],
            "optional_fields": ["subtitle", "description", "image", "metadata", "actions"],
            "purpose": "Rich metadata card",
        },
        "timeline": {
            "required_fields": ["steps"],
            "optional_fields": ["direction"],
            "purpose": "Step-by-step visual process",
        },
        "comparison": {
            "required_fields": ["left", "right"],
            "optional_fields": ["highlight_differences"],
            "purpose": "Side-by-side comparison",
        },
        "quote": {
            "required_fields": ["text"],
            "optional_fields": ["author", "background_color"],
            "purpose": "Highlighted quote or insight",
        },
        "playlist": {
            "required_fields": ["items"],
            "optional_fields": ["title"],
            "purpose": "List of related items/links",
        },
        "alert": {
            "required_fields": ["message"],
            "optional_fields": ["level", "title"],
            "purpose": "Callout box (info/warning/error)",
        },
        "divider": {
            "required_fields": [],
            "optional_fields": ["style", "color"],
            "purpose": "Visual separator",
        },
        "sources": {
            "required_fields": ["items"],
            "optional_fields": [],
            "purpose": "Document references and citations",
        },
        "sources_detailed": {
            "required_fields": ["items"],
            "optional_fields": ["show_preview"],
            "purpose": "Sources with preview snippets",
        },
    }
    
    return configs.get(block_type, {})
