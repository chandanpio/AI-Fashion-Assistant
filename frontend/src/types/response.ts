/**
 * Response types - Simple data structure from backend
 * Backend no longer generates UI blocks, just returns raw data + intent
 */

export interface SourceInfo {
  source: string;
  page?: string | number | null;
}

export interface ChatResponse {
  answer: string;
  sources: SourceInfo[];
  detected_intent?: string;
  data_type?: string;  // "weather" | "comparison" | etc. - signals frontend what to render
  _weather_data?: {    // Weather JSON data for WeatherCard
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
  debug?: {
    detected_intent?: string;
    execution_mode?: string;
    trace_summary?: string[];
  };
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  detected_intent?: string;
  sources?: SourceInfo[];
  timestamp: number;
}
