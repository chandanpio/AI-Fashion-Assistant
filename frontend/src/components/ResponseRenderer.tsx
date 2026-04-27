import type { ReactNode } from "react";
import { MarkdownBlock } from "../blocks/MarkdownBlock";
import { WeatherCardBlock } from "../blocks/WeatherCardBlock";
import type { SourceInfo } from "../types/response";
import type { ResponseComponent } from "../types/message";

interface ResponseRendererProps {
  answer: string;
  detected_intent?: string;
  data_type?: string;  // Legacy
  components?: ResponseComponent[];  // NEW: structured components array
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
 * Takes answer text + structured components array, renders appropriately.
 * Components are typed, allowing frontend to render anything backend sends.
 * 
 * Architecture:
 * - Backend: Sends structured data with type + data for each component
 * - Frontend: Iterates components, renders based on type
 * - Benefit: Scalable, clean separation, easy to add new types
 */
export function ResponseRenderer({ 
  answer, 
  detected_intent, 
  data_type,  // Legacy
  components,  // NEW
  _weather_data, 
  _forecast_days, 
  sources 
}: ResponseRendererProps) {
  if (!answer && (!components || components.length === 0)) {
    return <div className="text-gray-500 italic">No response</div>;
  }

  // Debug logging
  console.log("📦 ResponseRenderer received:", {
    intent: detected_intent,
    dataType: data_type,
    componentsCount: components?.length || 0,
    hasWeatherData: !!_weather_data,
  });

  // Filter out empty sources
  const validSources = sources?.filter(s => s.source && s.source.trim()) || [];

  // NEW: Render components array if available (modern approach)
  if (components && components.length > 0) {
    return (
      <div className="space-y-4">
        {/* Answer text at top */}
        {answer && (
          <MarkdownBlock content={answer} />
        )}
        
        {/* Render each component based on type */}
        {components.map((component, idx) => (
          <div key={idx} className="space-y-2">
            {renderComponent(component)}
          </div>
        ))}
        
        {/* Sources */}
        {validSources.length > 0 && renderSources(validSources)}
      </div>
    );
  }

  // LEGACY: Handle old data_type + _weather_data approach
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
          }}
          recommended_items={[]}
          forecast_days={_forecast_days}
        />
        
        {cleanAnswer && (
          <MarkdownBlock content={cleanAnswer} />
        )}
        
        {validSources.length > 0 && renderSources(validSources)}
      </div>
    );
  }

  // FALLBACK: Just render answer as markdown
  return (
    <div className="space-y-4">
      <MarkdownBlock content={answer} />
      
      {validSources.length > 0 && renderSources(validSources)}
    </div>
  );
}

/**
 * Render individual component based on type
 */
function renderComponent(component: ResponseComponent): ReactNode {
  const { type, data, forecast } = component;

  console.log(`🎨 Rendering component type: ${type}`);

  switch (type) {
    case "weather":
      return (
        <WeatherCardBlock
          weather={{
            location: data.city || data.location || "Unknown",
            temperature: data.temp,
            condition: data.condition,
            humidity: data.humidity,
            wind_speed: data.wind_speed,
            description: data.description,
            feels_like: data.feels_like,
            visibility: data.visibility,
            pressure: data.pressure,
            clouds: data.clouds,
            forecast_days: forecast,
          }}
          recommended_items={[]}
        />
      );

    case "comparison":
      // Comparison table component
      return (
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  {data.columns?.map((col: string, idx: number) => (
                    <th key={idx} className="px-4 py-2 text-left text-sm font-semibold text-gray-700">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.rows?.map((row: any[], rowIdx: number) => (
                  <tr key={rowIdx} className="border-b border-gray-200 hover:bg-gray-50">
                    {row.map((cell: any, cellIdx: number) => (
                      <td key={cellIdx} className="px-4 py-2 text-sm text-gray-700">
                        {cell}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      );

    case "table":
      // Generic data table
      return (
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
          {data.title && (
            <div className="px-4 py-3 bg-gray-50 border-b border-gray-200 font-semibold text-gray-800">
              {data.title}
            </div>
          )}
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  {data.columns?.map((col: string, idx: number) => (
                    <th key={idx} className="px-4 py-2 text-left text-sm font-semibold text-gray-700">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.rows?.map((row: any[], rowIdx: number) => (
                  <tr key={rowIdx} className="border-b border-gray-200 hover:bg-gray-50">
                    {row.map((cell: any, cellIdx: number) => (
                      <td key={cellIdx} className="px-4 py-2 text-sm text-gray-700">
                        {cell}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      );

    case "product":
      // Product card - for fashion items
      return (
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          {data.image && (
            <img src={data.image} alt={data.name} className="w-full h-48 object-cover rounded mb-3" />
          )}
          <h3 className="font-semibold text-gray-800">{data.name}</h3>
          {data.price && <p className="text-gray-600">${data.price}</p>}
          {data.description && <p className="text-sm text-gray-600 mt-2">{data.description}</p>}
        </div>
      );

    case "outfit":
      // Outfit recommendation
      return (
        <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg border border-purple-200 p-4">
          <h3 className="font-semibold text-gray-800 mb-2">{data.name || "Outfit Recommendation"}</h3>
          {data.items && (
            <ul className="space-y-2">
              {data.items.map((item: any, idx: number) => (
                <li key={idx} className="text-sm text-gray-700">
                  • {typeof item === 'string' ? item : item.name}
                </li>
              ))}
            </ul>
          )}
          {data.description && <p className="text-sm text-gray-600 mt-3">{data.description}</p>}
        </div>
      );

    case "gallery":
      // Image gallery
      return (
        <div>
          {data.title && <h3 className="font-semibold text-gray-800 mb-3">{data.title}</h3>}
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {data.items?.map((item: any, idx: number) => (
              <div key={idx} className="rounded-lg overflow-hidden bg-gray-100">
                <img
                  src={typeof item === 'string' ? item : item.image}
                  alt={typeof item === 'string' ? `Gallery ${idx}` : item.title}
                  className="w-full h-32 object-cover"
                />
              </div>
            ))}
          </div>
        </div>
      );

    case "markdown":
      // Markdown content
      return <MarkdownBlock content={data.text || data.content || ""} />;

    default:
      console.warn(`Unknown component type: ${type}`);
      return <div className="text-gray-500 italic">Unknown component type: {type}</div>;
  }
}

/**
 * Render sources section
 */
function renderSources(sources: SourceInfo[]): ReactNode {
  return (
    <div className="mt-4 pt-4 border-t border-gray-200">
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
