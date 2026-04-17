"""
Block Generator

Converts orchestrator results into structured block objects.
Handles all 15+ block types with LLM assistance for complex types.
"""

import json
from typing import Any, Dict, List, Optional, TypedDict
from loguru import logger


class Block(TypedDict, total=False):
    """Base block structure that all blocks share"""
    id: str
    type: str


class TextBlock(Block):
    text: str


class MarkdownBlock(Block):
    content: str
    syntax_highlighting: Optional[bool]


class ImageBlock(Block):
    src: str
    alt: str
    width: Optional[int]
    height: Optional[int]
    thumbnail: Optional[bool]
    zoom: Optional[bool]
    caption: Optional[str]


class ImageGalleryBlock(Block):
    images: List[Dict[str, Any]]
    layout: Optional[str]
    columns: Optional[int]


class TableBlock(Block):
    headers: List[str]
    rows: List[List[str]]
    sortable: Optional[bool]
    filterable: Optional[bool]


class ChartBlock(Block):
    chart_type: str
    data: List[Dict[str, Any]]
    title: Optional[str]
    x_axis: Optional[str]
    colors: Optional[List[str]]


class CodeBlock(Block):
    language: str
    code: str
    filename: Optional[str]
    copy_button: Optional[bool]
    line_numbers: Optional[bool]


class CardBlock(Block):
    title: str
    content: str
    metadata: Optional[Dict[str, str]]
    icon: Optional[str]
    link: Optional[str]


class TimelineBlock(Block):
    items: List[Dict[str, Any]]
    direction: Optional[str]


class ComparisonBlock(Block):
    left_title: str
    right_title: str
    items: List[Dict[str, Any]]
    left_color: Optional[str]
    right_color: Optional[str]


class QuoteBlock(Block):
    text: str
    author: Optional[str]
    source: Optional[str]
    style: Optional[str]


class PlaylistBlock(Block):
    items: List[Dict[str, str]]
    title: Optional[str]
    variant: Optional[str]


class AlertBlock(Block):
    message: str
    alert_type: Optional[str]
    icon: Optional[str]
    dismissible: Optional[bool]


class DividerBlock(Block):
    pass


class MermaidBlock(Block):
    code: str
    title: Optional[str]


class SourcesBlock(Block):
    """Legacy sources block for backward compatibility"""
    items: List[Dict[str, Any]]


class SourcesDetailedBlock(Block):
    sources: List[Dict[str, Any]]


BlockType = (
    TextBlock | MarkdownBlock | ImageBlock | ImageGalleryBlock | TableBlock |
    ChartBlock | CodeBlock | CardBlock | TimelineBlock | ComparisonBlock |
    QuoteBlock | PlaylistBlock | AlertBlock | DividerBlock | SourcesBlock |
    SourcesDetailedBlock
)


class BlockGenerator:
    """Generates structured blocks from orchestrator results"""
    
    def __init__(self, block_id_prefix: str = "block"):
        self.block_id_prefix = block_id_prefix
        self.block_counter = 0
    
    def _next_id(self, block_type: str) -> str:
        """Generate unique block ID"""
        self.block_counter += 1
        return f"{self.block_id_prefix}_{block_type}_{self.block_counter}"
    
    def text_block(self, text: str) -> TextBlock:
        """Create text block"""
        return TextBlock(
            id=self._next_id("text"),
            type="text",
            text=text,
        )
    
    def markdown_block(
        self, 
        content: str,
        syntax_highlighting: bool = True
    ) -> MarkdownBlock:
        """Create markdown block"""
        return MarkdownBlock(
            id=self._next_id("markdown"),
            type="markdown",
            content=content,
            syntax_highlighting=syntax_highlighting,
        )
    
    def image_block(
        self,
        src: str,
        alt: str,
        caption: Optional[str] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        zoom: bool = True,
    ) -> ImageBlock:
        """Create image block"""
        return ImageBlock(
            id=self._next_id("image"),
            type="image",
            src=src,
            alt=alt,
            caption=caption,
            width=width,
            height=height,
            zoom=zoom,
        )
    
    def image_gallery_block(
        self,
        images: List[Dict[str, Any]],
        layout: str = "grid",
        columns: int = 3,
    ) -> ImageGalleryBlock:
        """Create image gallery block"""
        return ImageGalleryBlock(
            id=self._next_id("gallery"),
            type="image_gallery",
            images=images,
            layout=layout,
            columns=columns,
        )
    
    def table_block(
        self,
        headers: List[str],
        rows: List[List[str]],
        sortable: bool = True,
        filterable: bool = True,
    ) -> TableBlock:
        """Create table block"""
        return TableBlock(
            id=self._next_id("table"),
            type="table",
            headers=headers,
            rows=rows,
            sortable=sortable,
            filterable=filterable,
        )
    
    def chart_block(
        self,
        chart_type: str,  # "bar", "line", "pie", "area"
        data: List[Dict[str, Any]],
        title: Optional[str] = None,
        x_axis: Optional[str] = None,
        colors: Optional[List[str]] = None,
    ) -> ChartBlock:
        """Create chart block"""
        return ChartBlock(
            id=self._next_id("chart"),
            type="chart",
            chart_type=chart_type,
            data=data,
            title=title,
            x_axis=x_axis,
            colors=colors or ["#3b82f6", "#ef4444", "#10b981", "#f59e0b"],
        )
    
    def code_block(
        self,
        code: str,
        language: str,
        filename: Optional[str] = None,
        copy_button: bool = True,
        line_numbers: bool = True,
    ) -> CodeBlock:
        """Create code block"""
        return CodeBlock(
            id=self._next_id("code"),
            type="code",
            code=code,
            language=language,
            filename=filename,
            copy_button=copy_button,
            line_numbers=line_numbers,
        )
    
    def card_block(
        self,
        title: str,
        subtitle: Optional[str] = None,
        description: Optional[str] = None,
        image: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        actions: Optional[List[Dict[str, Any]]] = None,
    ) -> CardBlock:
        """Create card block with metadata"""
        return CardBlock(
            id=self._next_id("card"),
            type="card",
            title=title,
            subtitle=subtitle,
            description=description,
            image=image,
            metadata=metadata,
            actions=actions,
        )
    
    def timeline_block(
        self,
        items: List[Dict[str, Any]],
        direction: str = "vertical",
    ) -> TimelineBlock:
        """Create timeline block"""
        return TimelineBlock(
            id=self._next_id("timeline"),
            type="timeline",
            items=items,
            direction=direction,
        )
    
    def comparison_block(
        self,
        left_title: str,
        right_title: str,
        items: List[Dict[str, Any]],
        left_color: Optional[str] = None,
        right_color: Optional[str] = None,
    ) -> ComparisonBlock:
        """Create comparison block"""
        return ComparisonBlock(
            id=self._next_id("comparison"),
            type="comparison",
            left_title=left_title,
            right_title=right_title,
            items=items,
            left_color=left_color,
            right_color=right_color,
        )
    
    def quote_block(
        self,
        text: str,
        author: Optional[str] = None,
        source: Optional[str] = None,
        style: str = "primary",
    ) -> QuoteBlock:
        """Create quote block"""
        return QuoteBlock(
            id=self._next_id("quote"),
            type="quote",
            text=text,
            author=author,
            source=source,
            style=style,
        )
    
    def playlist_block(
        self,
        items: List[Dict[str, str]],
        title: Optional[str] = None,
    ) -> PlaylistBlock:
        """Create playlist block"""
        return PlaylistBlock(
            id=self._next_id("playlist"),
            type="playlist",
            items=items,
            title=title,
        )
    
    def alert_block(
        self,
        message: str,
        alert_type: str = "info",
        icon: Optional[str] = None,
        dismissible: bool = True,
    ) -> AlertBlock:
        """Create alert block"""
        return AlertBlock(
            id=self._next_id("alert"),
            type="alert",
            message=message,
            alert_type=alert_type,
            icon=icon,
            dismissible=dismissible,
        )
    
    def divider_block(self) -> DividerBlock:
        """Create divider block"""
        return DividerBlock(
            id=self._next_id("divider"),
            type="divider",
        )
    
    def mermaid_block(
        self,
        code: str,
        title: Optional[str] = None,
    ) -> MermaidBlock:
        """Create mermaid diagram block
        
        Args:
            code: Mermaid diagram syntax (flowchart, graph, etc.)
            title: Optional title for the diagram
        """
        return MermaidBlock(
            id=self._next_id("mermaid"),
            type="mermaid",
            code=code,
            title=title,
        )
    
    def sources_block(
        self,
        items: List[Dict[str, Any]],
    ) -> SourcesBlock:
        """Create sources block"""
        return SourcesBlock(
            id=self._next_id("sources"),
            type="sources",
            items=items,
        )
    
    def sources_detailed_block(
        self,
        sources: List[Dict[str, Any]],
    ) -> SourcesDetailedBlock:
        """Create sources detailed block"""
        return SourcesDetailedBlock(
            id=self._next_id("sources_detailed"),
            type="sources_detailed",
            sources=sources,
        )
    
    def reasoning_block(
        self,
        steps: List[str],
    ) -> "ReasoningBlock":
        """Create reasoning/trace block"""
        from orchestrator.ui.blocks import ReasoningBlock
        return ReasoningBlock(
            id=self._next_id("reasoning"),
            type="reasoning",
            steps=steps,
        )
    
    def generate_blocks_for_strategy(
        self,
        strategy: List[str],
        answer: str,
        sources: List[Dict[str, Any]],
        **context
    ) -> List[BlockType]:
        """
        Generate list of blocks based on strategy.
        
        This is called AFTER orchestrator finishes to create blocks.
        For eager generation, individual blocks are emitted during execution.
        
        Args:
            strategy: List of block types to generate (e.g., ["comparison", "table", "sources"])
            answer: Main answer text from orchestrator
            sources: List of sources from orchestrator
            context: Additional data for specific blocks
            
        Returns:
            List of generated blocks
        """
        blocks: List[BlockType] = []
        
        try:
            for block_type in strategy:
                if block_type == "text":
                    blocks.append(self.text_block(answer))
                
                elif block_type == "markdown":
                    blocks.append(self.markdown_block(answer))
                
                elif block_type == "sources" and sources:
                    blocks.append(self.sources_block(sources))
                
                elif block_type == "sources_detailed" and sources:
                    blocks.append(self.sources_detailed_block(sources))
                
                elif block_type == "table" and context.get("table_data"):
                    data = context["table_data"]
                    blocks.append(self.table_block(
                        headers=data.get("headers", []),
                        rows=data.get("rows", []),
                    ))
                
                elif block_type == "chart" and context.get("chart_data"):
                    data = context["chart_data"]
                    blocks.append(self.chart_block(
                        chart_type=data.get("type", "bar"),
                        data=data.get("data", []),
                        title=context.get("title"),
                    ))
                
                elif block_type == "code" and context.get("code_snippet"):
                    code_data = context["code_snippet"]
                    blocks.append(self.code_block(
                        code=code_data.get("code", ""),
                        language=code_data.get("language", "python"),
                    ))
                
                elif block_type == "timeline" and context.get("steps"):
                    blocks.append(self.timeline_block(context["steps"]))
                
                elif block_type == "comparison" and context.get("comparison_data"):
                    comp = context["comparison_data"]
                    blocks.append(self.comparison_block(
                        left=comp.get("left", {}),
                        right=comp.get("right", {}),
                    ))
                
                elif block_type == "image" and context.get("image_url"):
                    blocks.append(self.image_block(
                        src=context["image_url"],
                        alt=context.get("alt_text", "Image"),
                    ))
                
                elif block_type == "image_gallery" and context.get("images"):
                    blocks.append(self.image_gallery_block(context["images"]))
                
                elif block_type == "card" and context.get("card_data"):
                    card = context["card_data"]
                    blocks.append(self.card_block(
                        title=card.get("title", ""),
                        subtitle=card.get("subtitle"),
                        description=card.get("description"),
                    ))
                
                elif block_type == "quote" and context.get("quote"):
                    blocks.append(self.quote_block(context["quote"]))
                
                elif block_type == "playlist" and context.get("items"):
                    blocks.append(self.playlist_block(context["items"]))
                
                elif block_type == "alert" and context.get("alert_message"):
                    blocks.append(self.alert_block(context["alert_message"]))
                
                elif block_type == "divider":
                    blocks.append(self.divider_block())
        
        except Exception as e:
            logger.error(f"Error generating blocks: {e}")
            # Graceful fallback: return text block
            blocks = [self.text_block(answer)]
        
        return blocks
