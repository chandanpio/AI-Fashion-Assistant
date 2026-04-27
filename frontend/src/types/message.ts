import type { Block } from "./blocks";
import type { SourceInfo } from "./response";

/**
 * Component structure for structured response parts
 * Backend sends typed data, frontend renders appropriately
 */
export type ResponseComponent = {
  type: "weather" | "comparison" | "table" | "product" | "outfit" | "gallery" | "markdown";
  data: any;
  forecast?: any[];  // For weather components
};

/**
 * Message type for chat messages
 * Phase 3: Simplified to use detected_intent + sources instead of blocks
 * Processing stages: Shows thinking steps like ChatGPT/Gemini
 */
export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;  // Unix timestamp in milliseconds
  
  // Phase 3: New response format fields
  detected_intent?: string;       // Type of response (card, weather, comparison, etc.)
  sources?: SourceInfo[];         // Source information
  data_type?: string;             // Legacy: "weather" | "comparison" | etc.
  
  // Components array - structured response parts
  components?: ResponseComponent[];  // Array of typed components
  
  // Weather-specific data (legacy - kept for backward compatibility)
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
  
  // Processing stages (shows thinking steps like ChatGPT)
  stage?: "starting" | "processing" | "generating" | "done";  // Current processing stage
  processingSteps?: Array<{       // Collapsible list of steps taken
    message: string;
    stage: "starting" | "processing" | "generating";
    timestamp: number;
  }>;
  isProcessingCollapsed?: boolean; // Hide processing steps once response arrives
  
  // Legacy fields (deprecated - for backward compatibility)
  blocks?: Block[];
  status?: string[];
  isStreaming?: boolean;
  trace?: string[];
};
