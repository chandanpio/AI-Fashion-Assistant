import type { WeatherCardBlock as WeatherCardBlockType, FashionItem } from "../types/blocks";

type Props = Omit<WeatherCardBlockType, "id" | "type"> & {
  available_items?: FashionItem[];
};

export function WeatherCardBlock({
  weather,
  recommended_items = [],
  forecast_days = [],
  available_items = [],
}: Props) {
  // ✅ Safe fallback
  if (!weather) return null;

  // DEBUG: Log forecast data structure
  if (forecast_days && forecast_days.length > 0) {
    console.log("🌦️ WeatherCardBlock forecast_days:", forecast_days);
    console.log("📊 First forecast item keys:", Object.keys(forecast_days[0]));
  }

  // ✅ Map recommended items safely
  const recommendedItemsDetails = available_items.filter((item) =>
    recommended_items?.includes(item.id)
  );

  return (
    <div className="rounded-2xl p-6 shadow-lg border bg-[var(--color-bg-surface)] border-[var(--color-border-light)]">
      
      {/* ================= HEADER ================= */}
      <div className="mb-6">
        <h3 className="text-2xl font-bold mb-1 font-[var(--font-heading)] text-[var(--color-text-primary)]">
          🌤 Weather
        </h3>
        <p className="text-lg font-semibold text-[var(--color-text-primary)]">
          {weather.location || "Unknown Location"}
        </p>
      </div>

      {/* ================= CURRENT WEATHER ================= */}
      <div
        className="rounded-xl p-6 mb-6 shadow-md text-white relative overflow-hidden"
        style={{ background: getWeatherGradient(weather.condition) }}
      >
        {/* Glow overlay */}
        <div className="absolute inset-0 opacity-10 bg-white blur-2xl" />

        <div className="relative z-10">
          {/* Top Row */}
          <div className="flex justify-between items-start flex-wrap gap-4">
            <div className="flex items-center gap-4">
              <div className="text-6xl">{getWeatherIcon(weather.condition)}</div>

              <div>
                <div className="text-5xl font-bold">
                  {Math.round(weather.temperature || 0)}°
                </div>
                <div className="capitalize opacity-90">
                  {weather.condition || "N/A"}
                </div>
              </div>
            </div>

            {weather.feels_like !== undefined && (
              <div className="text-right">
                <div className="text-xs opacity-70">Feels like</div>
                <div className="text-2xl font-bold">
                  {Math.round(weather.feels_like)}°
                </div>
              </div>
            )}
          </div>

          {/* Metrics */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 border-t border-white/20 pt-4 text-sm">
            <Metric label="Humidity" value={`${weather.humidity ?? "--"}%`} />
            <Metric label="Wind" value={`${weather.wind_speed ?? "--"} m/s`} />
            {weather.visibility !== undefined && (
              <Metric label="Visibility" value={`${Math.round(weather.visibility)} km`} />
            )}
            {weather.pressure !== undefined && (
              <Metric label="Pressure" value={`${weather.pressure} hPa`} />
            )}
          </div>

          {/* Advice */}
          <div className="mt-6 p-4 rounded-lg bg-white/10 backdrop-blur-md flex gap-3 items-start">
            <span className="text-xl">{getWeatherAdviceEmoji(weather)}</span>
            <p className="text-sm leading-relaxed">
              {getWeatherAdvice(weather)}
            </p>
          </div>
        </div>
      </div>

      {/* ================= FORECAST ================= */}
      {forecast_days.length > 0 && (
        <div className="mb-6">
          <h4 className="text-lg font-semibold mb-3 text-[var(--color-text-primary)] font-[var(--font-heading)]">
            📅 Forecast
          </h4>

          <div className="flex gap-3 overflow-x-auto pb-2">
            {forecast_days.map((day, idx) => (
              <div
                key={idx}
                className="min-w-[100px] rounded-lg p-3 text-center bg-[var(--color-bg-hover)] border border-[var(--color-border-light)]"
              >
                <div className="text-xs text-[var(--color-text-secondary)] mb-1 font-medium">
                  {day.day || "N/A"}
                </div>

                <div className="text-2xl">{getWeatherIcon(day.condition)}</div>

                <div className="text-xs text-[var(--color-text-secondary)] mb-2">
                  {day.condition && day.condition.charAt(0).toUpperCase() + day.condition.slice(1)}
                </div>

                <div className="text-sm font-bold text-[var(--color-text-primary)]">
                  {Math.round(day.high || 0)}° / {Math.round(day.low || 0)}°
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ================= OUTFITS ================= */}
      {recommendedItemsDetails.length > 0 && (
        <div>
          <h4 className="text-lg font-semibold mb-4 text-[var(--color-text-primary)] font-[var(--font-heading)]">
            👗 Recommended Outfit
          </h4>

          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
            {recommendedItemsDetails.map((item) => (
              <div
                key={item.id}
                className="rounded-xl overflow-hidden border shadow-sm hover:shadow-md transition"
              >
                <div className="aspect-square bg-gray-100">
                  {item.image_url ? (
                    <img
                      src={item.image_url}
                      alt={item.name}
                      className="w-full h-full object-cover"
                      loading="lazy"
                    />
                  ) : (
                    <div className="flex items-center justify-center h-full text-3xl opacity-30">
                      👕
                    </div>
                  )}
                </div>

                <div className="p-2">
                  <p className="text-sm font-medium truncate">
                    {item.name}
                  </p>
                  <p className="text-xs text-gray-500 capitalize">
                    {item.category}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

/* ================= SMALL COMPONENT ================= */

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-xs opacity-70">{label}</div>
      <div className="text-lg font-semibold">{value}</div>
    </div>
  );
}

/* ================= HELPERS ================= */

function getWeatherIcon(condition: string = ""): string {
  const c = condition.toLowerCase();

  if (c.includes("rain")) return "🌧️";
  if (c.includes("snow")) return "❄️";
  if (c.includes("storm")) return "⛈️";
  if (c.includes("cloud")) return "☁️";
  if (c.includes("clear")) return "☀️";
  if (c.includes("fog")) return "🌫️";
  if (c.includes("wind")) return "💨";

  return "🌤️";
}

function getWeatherGradient(condition: string = ""): string {
  const c = condition.toLowerCase();

  if (c.includes("sun")) return "linear-gradient(135deg, #FDB813, #F59E0B)";
  if (c.includes("rain")) return "linear-gradient(135deg, #475569, #1E293B)";
  if (c.includes("cloud")) return "linear-gradient(135deg, #6B7280, #4B5563)";
  if (c.includes("storm")) return "linear-gradient(135deg, #0F172A, #020617)";
  if (c.includes("snow")) return "linear-gradient(135deg, #9CA3AF, #6B7280)";

  return "linear-gradient(135deg, #60A5FA, #2563EB)";
}

function getWeatherAdvice(weather: {
  temperature: number;
  condition: string;
  humidity: number;
}): string {
  const c = weather.condition.toLowerCase();
  const t = weather.temperature;

  if (c.includes("rain")) return "Carry an umbrella and wear waterproof layers.";
  if (c.includes("snow")) return "Wear warm layers and insulated footwear.";
  if (c.includes("storm")) return "Stay indoors if possible.";
  if (c.includes("sun")) return "Light clothing, sunglasses, and sunscreen recommended.";
  if (t > 30) return "Wear breathable fabrics like cotton or linen.";
  if (t < 10) return "Layer up with jackets and warm accessories.";
  if (weather.humidity > 70) return "Choose moisture-wicking fabrics.";

  return "Perfect weather for stylish outfits!";
}

function getWeatherAdviceEmoji(weather: {
  temperature: number;
  condition: string;
  humidity: number;
}) {
  const c = weather.condition.toLowerCase();

  if (c.includes("rain")) return "🌂";
  if (c.includes("snow")) return "❄️";
  if (c.includes("storm")) return "⛈️";
  if (c.includes("sun")) return "☀️";

  return "👌";
}