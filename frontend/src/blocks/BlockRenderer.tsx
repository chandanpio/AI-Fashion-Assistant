import type { Block } from "../types/blocks";
import { TextBlock } from "./TextBlock";
import { SourcesBlock } from "./SourcesBlock";
import { ReasoningBlock } from "./ReasoningBlock";
import { ConfidenceBlock } from "./ConfidenceBlock";
import { MarkdownBlock } from "./MarkdownBlock";
import { ImageBlock } from "./ImageBlock";
import { ImageGalleryBlock } from "./ImageGalleryBlock";
import { TableBlock } from "./TableBlock";
import { ChartBlock } from "./ChartBlock";
import { CodeBlock } from "./CodeBlock";
import { MermaidBlock } from "./MermaidBlock";
import { CardBlock } from "./CardBlock";
import { TimelineBlock } from "./TimelineBlock";
import { ComparisonBlock } from "./ComparisonBlock";
import { QuoteBlock } from "./QuoteBlock";
import { PlaylistBlock } from "./PlaylistBlock";
import { AlertBlock } from "./AlertBlock";
import { DividerBlock } from "./DividerBlock";
import { SourcesDetailedBlock } from "./SourcesDetailedBlock";
// Fashion-specific blocks (Phase 3)
import { WardrobeGridBlock } from "./WardrobeGridBlock";
import { OutfitBuilderBlock } from "./OutfitBuilderBlock";
import { WeatherCardBlock } from "./WeatherCardBlock";

type Props = {
  blocks: Block[];
};

export function BlockRenderer({ blocks }: Props) {
  if (!blocks || blocks.length === 0) {
    return null;
  }

  console.log(`🎬 BlockRenderer rendering ${blocks.length} blocks:`, 
    blocks.map(b => ({ 
      type: (b as any).type, 
      id: (b as any).id, 
      hasContent: "content" in b, 
      contentLength: ((b as any).content?.length || 0),
      rawBlock: b
    }))
  );

  return (
    <div className="space-y-5">
      {blocks.map((block) => {
        console.log(`📦 BlockRenderer processing block:`, { 
          type: (block as any).type, 
          id: (block as any).id,
          fullBlock: block
        });
        switch (block.type) {
          // Legacy blocks
          case "text":
            return (
              <TextBlock
                key={block.id}
                text={block.text}
              />
            );

          case "sources":
            return (
              <SourcesBlock
                key={block.id}
                items={(block.items as any[]).map(item => ({ source: item.source, page: item.page || null }))}
              />
            );

          case "reasoning":
            return (
              <ReasoningBlock
                key={block.id}
                steps={block.steps}
              />
            );

          case "confidence":
            return (
              <ConfidenceBlock
                key={block.id}
                score={block.score}
              />
            );

          // New Phase 3 blocks
          case "markdown":
            console.log(`✏️ Creating MarkdownBlock with content:`, {
              id: block.id,
              contentLength: (block as any).content?.length,
              contentPreview: (block as any).content?.substring(0, 80)
            });
            return (
              <MarkdownBlock
                key={block.id}
                content={block.content}
                syntax_highlighting={block.syntax_highlighting}
              />
            );

          case "image":
            return (
              <ImageBlock
                key={block.id}
                src={block.src}
                alt={block.alt}
                caption={block.caption}
                width={block.width}
                height={block.height}
                zoom={block.zoom}
              />
            );

          case "image_gallery":
            return (
              <ImageGalleryBlock
                key={block.id}
                images={block.images}
                layout={block.layout}
                columns={block.columns}
              />
            );

          case "table":
            return (
              <TableBlock
                key={block.id}
                headers={block.headers}
                rows={block.rows}
                sortable={block.sortable}
                filterable={block.filterable}
              />
            );

          case "chart":
            return (
              <ChartBlock
                key={block.id}
                chart_type={block.chart_type}
                data={block.data}
                title={block.title}
                x_axis={block.x_axis}
                colors={block.colors}
              />
            );

          case "code":
            return (
              <CodeBlock
                key={block.id}
                language={block.language}
                code={block.code}
                filename={block.filename}
                copy_button={block.copy_button}
                line_numbers={block.line_numbers}
              />
            );

          case "mermaid":
            console.log(`📊 Creating MermaidBlock:`, {
              id: block.id,
              codeLength: (block as any).code?.length,
              title: (block as any).title
            });
            return (
              <MermaidBlock
                key={block.id}
                code={block.code}
                title={block.title}
              />
            );

          case "card":
            return (
              <CardBlock
                key={block.id}
                title={block.title}
                content={block.content}
                metadata={block.metadata}
                icon={block.icon}
                link={block.link}
              />
            );

          case "timeline":
            return (
              <TimelineBlock
                key={block.id}
                items={block.items}
                direction={block.direction}
              />
            );

          case "comparison":
            return (
              <ComparisonBlock
                key={block.id}
                left_title={block.left_title}
                right_title={block.right_title}
                items={block.items}
                left_color={block.left_color}
                right_color={block.right_color}
              />
            );

          case "quote":
            return (
              <QuoteBlock
                key={block.id}
                text={block.text}
                author={block.author}
                source={block.source}
                style={block.style}
              />
            );

          case "playlist":
            return (
              <PlaylistBlock
                key={block.id}
                items={block.items}
                title={block.title}
              />
            );

          case "alert":
            return (
              <AlertBlock
                key={block.id}
                message={block.message}
                type={block.alert_type}
                icon={block.icon}
                dismissible={block.dismissible}
              />
            );

          case "divider":
            return <DividerBlock key={block.id} />;

          case "sources_detailed":
            return (
              <SourcesDetailedBlock
                key={block.id}
                sources={block.sources}
              />
            );

          // Fashion-specific blocks (Phase 3)
          case "wardrobe_grid":
            return (
              <WardrobeGridBlock
                key={block.id}
                items={block.items}
                filters={block.filters}
                view_mode={block.view_mode}
                total_count={block.total_count}
              />
            );

          case "outfit_builder":
            return (
              <OutfitBuilderBlock
                key={block.id}
                suggestions={block.suggestions}
                available_items={block.available_items}
                interaction={block.interaction}
              />
            );

          case "weather_card":
            return (
              <WeatherCardBlock
                key={block.id}
                weather={block.weather}
                recommended_items={block.recommended_items}
                forecast_days={block.forecast_days}
                available_items={block.available_items}
              />
            );

          case "laundry_planner":
            console.log(`🧺 Rendering LaundryPlannerBlock (not yet implemented)`);
            return (
              <div key={block.id} className="p-4 bg-yellow-50 rounded border border-yellow-200">
                <p className="text-sm">LaundryPlannerBlock - Coming Soon</p>
              </div>
            );

          case "missing_items":
            console.log(`🛍️ Rendering MissingItemsBlock (not yet implemented)`);
            return (
              <div key={block.id} className="p-4 bg-yellow-50 rounded border border-yellow-200">
                <p className="text-sm">MissingItemsBlock - Coming Soon</p>
              </div>
            );

          case "color_match":
            console.log(`🎨 Rendering ColorMatchBlock (not yet implemented)`);
            return (
              <div key={block.id} className="p-4 bg-yellow-50 rounded border border-yellow-200">
                <p className="text-sm">ColorMatchBlock - Coming Soon</p>
              </div>
            );

          default:
            // Fallback for unrecognized block types
            console.warn(`⚠️ Unrecognized block type: ${(block as any).type}`, block);
            return (
              <div key={(block as any).id} className="text-red-600 p-3 bg-red-50 rounded border border-red-200">
                <p className="text-sm font-semibold">Unrecognized block type: {(block as any).type}</p>
              </div>
            );
        }
      })}
    </div>
  );
}
