import type { Block } from "./blocks";
import type { SourceInfo } from "./response";

export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  blocks?: Block[];
  status?: string[];
  timestamp: Date;
  isStreaming?: boolean;
  detected_intent?: string;  // Phase 3: New format from backend
  sources?: SourceInfo[];     // Phase 3: New format from backend
  trace?: string[];           // Planning steps/trace from backend
  data_type?: string;        // "weather" | "comparison" | etc.
  _weather_data?: {          // Weather JSON data for WeatherCard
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
  _forecast_days?: Array<{    // 7-day forecast data
    day: string;
    high: number;
    low: number;
    condition: string;
    description: string;
    humidity: number;
    wind_speed: number;
    icon?: string;
  }>;
};
