import type { ReactNode } from "react";
import { MarkdownBlock } from "../blocks/MarkdownBlock";
import { CardRenderer } from "./CardRenderer";
import { WeatherCardBlock } from "../blocks/WeatherCardBlock";
import type { SourceInfo } from "../types/response";

interface ResponseRendererProps {
  answer: string;
  detected_intent?: string;
  data_type?: string;  // "weather" | "comparison" | etc.
  _weather_data?: {
    city: string;
    temp: number;
    feels_like: number;
    temp_min?: number;
    temp_max?: number;
    condition: string;
    description: string;
    humidity: number;
    wind_speed: number;
    visibility: number;
    pressure?: number;
    clouds?: number;
    icon?: string;
  };
  _forecast_days?: Array<{
    day: string;
    high: number;
    low: number;
    condition: string;
    description: string;
    humidity: number;
    wind_speed: number;
    icon?: string;
  }>;
  sources?: SourceInfo[];
}

/**
 * Modern Response Renderer - 🚀 Frontend handles all UI rendering
 * 
 * Takes answer text + data_type/detected_intent, decides how to render
 * This replaced the slow backend block generation
 */
export function ResponseRenderer({ answer, detected_intent, data_type, _weather_data, _forecast_days, sources }: ResponseRendererProps) {
  if (!answer) {
    return <div className="text-gray-500 italic">No response</div>;
  }

  // Debug logging
  console.log("📦 ResponseRenderer received:", {
    intent: detected_intent,
    dataType: data_type,
    hasWeatherData: !!_weather_data,
    forecastDaysCount: _forecast_days?.length || 0,
    forecastDaysStructure: _forecast_days?.[0] || "empty"
  });

  // Filter out empty sources
  const validSources = sources?.filter(s => s.source && s.source.trim()) || [];

  // 🌦️ PRIORITY 1: Render weather card if weather data is present
  if (data_type === "weather" && _weather_data) {
    // Remove tool output from answer text (e.g., "weather_search: {...json...}")
    const cleanAnswer = answer
      .replace(/weather_search:\s*\{[\s\S]*?\}(?:\n|$)/g, '')
      .replace(/^\s*[-*]\s+\*\*weather_search\*\*:[\s\S]*?(?=\n[-*]|$)/gm, '')
      .replace(/Temperatures:.*?(?=\n##|\n-|$)/s, '')  // Remove raw temp data
      .trim();
    
    return (
      <div className="space-y-4">
        <WeatherCardBlock 
          weather={{
            location: _weather_data.city,
            temperature: _weather_data.temp,
            condition: _weather_data.condition,
            humidity: _weather_data.humidity,
            wind_speed: _weather_data.wind_speed,
            description: _weather_data.description,
            feels_like: _weather_data.feels_like,
            visibility: _weather_data.visibility,
            pressure: _weather_data.pressure,
            clouds: _weather_data.clouds,
          } as any}
          recommended_items={[]}
          forecast_days={_forecast_days || undefined}
        />
        {cleanAnswer && <MarkdownBlock content={cleanAnswer} />}
        {validSources.length > 0 && <SourcesSection sources={validSources} />}
      </div>
    );
  }

  // 🎨 PRIORITY 2: Smart rendering based on detected_intent
  switch (detected_intent?.toLowerCase()) {
    case "card":
      // 🎴 Card View: Parse markdown headings into card components
      return <CardRenderer content={answer} sources={validSources} />;

    case "visual":
      // 📊 Visual/Diagram: Look for mermaid or SVG markers
      return renderVisualContent(answer, validSources);

    case "comparison":
      // 📊 Comparison: Render with table optimization
      return renderComparisonContent(answer, validSources);

    case "process":
      // 📋 Process/Steps: Emphasize step-by-step format
      return renderProcessContent(answer, validSources);

    default:
      // 📄 Default: Standard markdown rendering
      return (
        <div className="space-y-4">
          <MarkdownBlock content={answer} />
          {validSources.length > 0 && <SourcesSection sources={validSources} />}
        </div>
      );
  }
}

/**
 * Parse markdown into cards by ## headings
 * Example:
 *   ## Class
 *   A blueprint for objects...
 *
 *   ## Method
 *   A function inside a class...
 */
function renderVisualContent(answer: string, sources: SourceInfo[]): ReactNode {
  return (
    <div className="space-y-4">
      <MarkdownBlock content={answer} />
      {sources.length > 0 && <SourcesSection sources={sources} />}
    </div>
  );
}

function renderComparisonContent(answer: string, sources: SourceInfo[]): ReactNode {
  return (
    <div className="space-y-4">
      <MarkdownBlock content={answer} />
      {sources.length > 0 && <SourcesSection sources={sources} />}
    </div>
  );
}

function renderProcessContent(answer: string, sources: SourceInfo[]): ReactNode {
  // Highlight "step" keywords
  const highlightedAnswer = answer.replace(
    /step\s+\d+/gi,
    (match) => `**${match}**`
  );

  return (
    <div className="space-y-4">
      <MarkdownBlock content={highlightedAnswer} />
      {sources.length > 0 && <SourcesSection sources={sources} />}
    </div>
  );
}

function SourcesSection({ sources }: { sources: SourceInfo[] }): ReactNode {
  return (
    <div className="mt-6 pt-4 border-t border-gray-200">
      <h3 className="font-semibold text-sm text-gray-900 mb-2">📚 Sources</h3>
      <div className="space-y-1.5">
        {sources.map((source, idx) => (
          <div key={idx} className="p-2 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <p className="text-xs text-gray-600">{source.source}</p>
            {source.page && <p className="text-xs text-gray-500">Page {source.page}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}
