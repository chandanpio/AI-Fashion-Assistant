// ============ LEGACY BLOCKS (Phase 1-2) ============

export type TextBlock = {
  id: string;
  type: "text";
  text: string;
  size?: "sm" | "base" | "lg";
};

export type SourcesBlock = {
  id: string;
  type: "sources";
  items: { source: string; page?: string | null; tool?: string }[];
};

export type ReasoningBlock = {
  id: string;
  type: "reasoning";
  steps: string[];
  text?: string;
};

export type ConfidenceBlock = {
  id: string;
  type: "confidence";
  score: number;
};

// ============ NEW BLOCKS (Phase 3) ============

export type MarkdownBlock = {
  id: string;
  type: "markdown";
  content: string;
  syntax_highlighting?: boolean;
};

export type ImageBlock = {
  id: string;
  type: "image";
  src: string;
  alt: string;
  caption?: string;
  width?: number;
  height?: number;
  zoom?: boolean;
};

export type ImageGalleryBlock = {
  id: string;
  type: "image_gallery";
  images: Array<{ src: string; alt: string; caption?: string }>;
  layout?: "grid" | "carousel";
  columns?: number;
};

export type TableBlock = {
  id: string;
  type: "table";
  headers: string[];
  rows: string[][];
  sortable?: boolean;
  filterable?: boolean;
};

export type ChartBlock = {
  id: string;
  type: "chart";
  chart_type: "bar" | "line" | "pie" | "area";
  data: Array<Record<string, any>>;
  title?: string;
  x_axis?: string;
  y_axis?: string;
  colors?: string[];
};

export type CodeBlock = {
  id: string;
  type: "code";
  language: string;
  code: string;
  filename?: string;
  copy_button?: boolean;
  line_numbers?: boolean;
};

export type MermaidBlock = {
  id: string;
  type: "mermaid";
  code: string;
  title?: string;
};

export type CardBlock = {
  id: string;
  type: "card";
  title: string;
  content: string;
  metadata?: Record<string, string>;
  icon?: string;
  link?: string;
};

export type TimelineBlock = {
  id: string;
  type: "timeline";
  items: Array<{
    step: number;
    title: string;
    description: string;
    status?: "pending" | "in-progress" | "completed";
  }>;
  direction?: "vertical" | "horizontal";
};

export type ComparisonBlock = {
  id: string;
  type: "comparison";
  left_title: string;
  right_title: string;
  items: Array<{
    label: string;
    left_value: string;
    right_value: string;
  }>;
  left_color?: string;
  right_color?: string;
};

export type QuoteBlock = {
  id: string;
  type: "quote";
  text: string;
  author?: string;
  source?: string;
  style?: "primary" | "secondary" | "accent";
};

export type PlaylistBlock = {
  id: string;
  type: "playlist";
  title?: string;
  items: Array<{
    title: string;
    url: string;
    description?: string;
    icon?: string;
  }>;
  variant?: "list" | "links";
};

export type AlertBlock = {
  id: string;
  type: "alert";
  message: string;
  alert_type?: "info" | "warning" | "error" | "success";
  icon?: string;
  dismissible?: boolean;
};

export type DividerBlock = {
  id: string;
  type: "divider";
};

export type SourcesDetailedBlock = {
  id: string;
  type: "sources_detailed";
  sources: Array<{
    title: string;
    url: string;
    snippet?: string;
    relevance_score?: number;
  }>;
};

// ============ FASHION-SPECIFIC BLOCKS (Phase 3) ============

export type FashionItem = {
  id: string;
  name: string;
  category: string; // 'dress', 'shirt', 'pants', 'shoes', etc.
  color: string; // hex color
  image_url?: string;
  occasion: string[]; // ['casual', 'formal', 'sport']
  season: string[]; // ['spring', 'summer', 'fall', 'winter']
  status: 'available' | 'in_laundry' | 'missing';
  last_worn?: string; // ISO date string
  metadata?: Record<string, any>;
};

export type WardrobeGridBlock = {
  id: string;
  type: "wardrobe_grid";
  items: FashionItem[];
  filters: string[]; // ['category', 'color', 'occasion', 'season', 'status']
  view_mode?: 'grid' | 'list';
  total_count: number;
};

export type OutfitSuggestion = {
  id: string;
  name: string;
  items: string[]; // item IDs
  occasion: string;
  weather_suitable: string[]; // ['sunny', 'rainy', 'cold']
  confidence: number;
  reason: string;
};

export type OutfitBuilderBlock = {
  id: string;
  type: "outfit_builder";
  suggestions: OutfitSuggestion[];
  available_items: FashionItem[];
  interaction?: 'drag_drop' | 'select';
};

export type WeatherInfo = {
  location: string;
  temperature: number;
  condition: string; // 'sunny', 'rainy', 'cloudy', 'snowy'
  humidity: number;
  wind_speed: number;
  feels_like?: number;
  visibility?: number;
  pressure?: number;
  clouds?: number;
  description?: string;
  forecast_days?: Array<{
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

export type WeatherCardBlock = {
  id: string;
  type: "weather_card";
  weather: WeatherInfo;
  recommended_items: string[]; // item IDs
  forecast_days?: Array<{
    day: string;
    high: number;
    low: number;
    condition: string;
    description: string;
    humidity: number;
    wind_speed: number;
    icon?: string;
  }>;
  available_items?: FashionItem[]; // optional full item details
};

export type LaundryPlannerBlock = {
  id: string;
  type: "laundry_planner";
  in_laundry: FashionItem[];
  needs_washing: FashionItem[];
  schedule?: Array<{
    date: string;
    items: string[]; // item IDs
    notes?: string;
  }>;
};

export type MissingItemsBlock = {
  id: string;
  type: "missing_items";
  items: Array<{
    id: string;
    name: string;
    category: string;
    priority: 'high' | 'medium' | 'low';
    estimated_cost?: number;
    suggested_stores?: string[];
    reason?: string;
  }>;
  total_cost_estimate?: number;
};

export type ColorMatchBlock = {
  id: string;
  type: "color_match";
  primary_colors: string[]; // hex colors
  complementary: string[]; // hex colors
  matching_items: FashionItem[];
  palette_name?: string;
};

// ============ UNION TYPE ============

export type Block =
  | TextBlock
  | MarkdownBlock
  | ImageBlock
  | ImageGalleryBlock
  | TableBlock
  | ChartBlock
  | CodeBlock
  | MermaidBlock
  | CardBlock
  | TimelineBlock
  | ComparisonBlock
  | QuoteBlock
  | PlaylistBlock
  | AlertBlock
  | DividerBlock
  | SourcesBlock
  | SourcesDetailedBlock
  | ReasoningBlock
  | ConfidenceBlock
  // Fashion-specific blocks
  | WardrobeGridBlock
  | OutfitBuilderBlock
  | WeatherCardBlock
  | LaundryPlannerBlock
  | MissingItemsBlock
  | ColorMatchBlock;

