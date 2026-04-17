import { useState } from "react";
import type { OutfitBuilderBlock as OutfitBuilderBlockType, OutfitSuggestion, FashionItem } from "../types/blocks";

type Props = Omit<OutfitBuilderBlockType, 'id' | 'type'>;

/**
 * Outfit Builder Block Component
 * Displays outfit suggestions and allows users to build custom outfits
 */
export function OutfitBuilderBlock({ suggestions, available_items }: Props) {
  const [selectedSuggestion, setSelectedSuggestion] = useState<OutfitSuggestion | null>(
    suggestions[0] || null
  );
  const [selectedItemIds, setSelectedItemIds] = useState<string[]>(
    suggestions[0]?.items || []
  );

  // Get selected items details
  const selectedItems = available_items.filter(item => 
    selectedItemIds.includes(item.id)
  );

  // Handle item toggle
  function toggleItem(itemId: string) {
    if (selectedItemIds.includes(itemId)) {
      setSelectedItemIds(selectedItemIds.filter(id => id !== itemId));
    } else {
      setSelectedItemIds([...selectedItemIds, itemId]);
    }
  }

  return (
    <div 
      className="rounded-2xl p-6 shadow-lg"
      style={{ 
        background: 'var(--color-bg-surface)',
        border: '1px solid var(--color-border-light)'
      }}
    >
      {/* Header */}
      <div className="mb-6">
        <h3 
          className="text-2xl font-bold mb-2"
          style={{ 
            fontFamily: 'var(--font-heading)',
            color: 'var(--color-text-primary)'
          }}
        >
          Outfit Builder
        </h3>
        <p 
          className="text-sm"
          style={{ color: 'var(--color-text-secondary)' }}
        >
          {suggestions.length} AI-curated suggestions • {available_items.length} items available
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Suggestions */}
        <div>
          <h4 
            className="text-lg font-semibold mb-4"
            style={{ 
              fontFamily: 'var(--font-heading)',
              color: 'var(--color-text-primary)'
            }}
          >
            AI Suggestions
          </h4>
          
          <div className="space-y-3">
            {suggestions.map(suggestion => (
              <SuggestionCard
                key={suggestion.id}
                suggestion={suggestion}
                items={available_items.filter(item => suggestion.items.includes(item.id))}
                isSelected={selectedSuggestion?.id === suggestion.id}
                onSelect={() => {
                  setSelectedSuggestion(suggestion);
                  setSelectedItemIds(suggestion.items);
                }}
              />
            ))}
          </div>

          {suggestions.length === 0 && (
            <div 
              className="text-center py-8 rounded-xl"
              style={{ background: 'var(--color-bg-hover)' }}
            >
              <p style={{ color: 'var(--color-text-secondary)' }}>
                No suggestions available
              </p>
            </div>
          )}
        </div>

        {/* Right: Current Outfit Preview */}
        <div>
          <h4 
            className="text-lg font-semibold mb-4"
            style={{ 
              fontFamily: 'var(--font-heading)',
              color: 'var(--color-text-primary)'
            }}
          >
            Current Outfit ({selectedItems.length} items)
          </h4>

          <div 
            className="rounded-xl p-6 mb-4"
            style={{ 
              background: 'var(--gradient-hero)',
              border: '1px solid var(--color-border-light)'
            }}
          >
            {selectedItems.length > 0 ? (
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                {selectedItems.map(item => (
                  <div
                    key={item.id}
                    className="relative rounded-lg overflow-hidden shadow-md"
                    style={{ background: 'var(--color-bg-surface)' }}
                  >
                    <div 
                      className="aspect-square"
                      style={{ background: item.color || 'var(--color-bg-hover)' }}
                    >
                      {item.image_url ? (
                        <img 
                          src={item.image_url} 
                          alt={item.name}
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center text-3xl opacity-30">
                          👕
                        </div>
                      )}
                    </div>
                    
                    <div className="p-2">
                      <p 
                        className="text-xs font-medium truncate"
                        style={{ color: 'var(--color-text-primary)' }}
                      >
                        {item.name}
                      </p>
                      <p 
                        className="text-xs capitalize"
                        style={{ color: 'var(--color-text-secondary)' }}
                      >
                        {item.category}
                      </p>
                    </div>

                    {/* Remove button */}
                    <button
                      onClick={() => toggleItem(item.id)}
                      className="absolute top-2 right-2 w-6 h-6 rounded-full flex items-center justify-center shadow-md transition-all hover:scale-110"
                      style={{ 
                        background: 'var(--color-error)',
                        color: 'white'
                      }}
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="text-6xl mb-2 opacity-20">👗</div>
                <p style={{ color: 'var(--color-text-secondary)' }}>
                  Select items to build your outfit
                </p>
              </div>
            )}
          </div>

          {/* Action Buttons */}
          <div className="flex gap-3">
            <button
              className="flex-1 py-3 rounded-lg font-semibold transition-all hover:shadow-lg"
              style={{
                background: 'var(--gradient-accent)',
                color: 'white',
                fontFamily: 'var(--font-body)'
              }}
            >
              Save Outfit
            </button>
            <button
              onClick={() => setSelectedItemIds([])}
              className="px-6 py-3 rounded-lg font-semibold transition-all"
              style={{
                background: 'var(--color-bg-hover)',
                color: 'var(--color-text-primary)',
                fontFamily: 'var(--font-body)',
                border: '1px solid var(--color-border-light)'
              }}
            >
              Clear
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * Individual suggestion card
 */
function SuggestionCard({ 
  suggestion, 
  items, 
  isSelected, 
  onSelect 
}: { 
  suggestion: OutfitSuggestion;
  items: FashionItem[];
  isSelected: boolean;
  onSelect: () => void;
}) {
  return (
    <div
      onClick={onSelect}
      className="p-4 rounded-xl cursor-pointer transition-all hover:shadow-md"
      style={{
        background: isSelected ? 'var(--gradient-hero)' : 'var(--color-bg-surface)',
        border: `2px solid ${isSelected ? 'var(--color-accent)' : 'var(--color-border-light)'}`,
      }}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <h5 
            className="font-semibold mb-1"
            style={{ 
              color: 'var(--color-text-primary)',
              fontFamily: 'var(--font-body)'
            }}
          >
            {suggestion.name}
          </h5>
          <div className="flex flex-wrap gap-2 text-xs">
            <span 
              className="px-2 py-1 rounded"
              style={{ 
                background: 'var(--color-bg-hover)',
                color: 'var(--color-text-secondary)'
              }}
            >
              {suggestion.occasion}
            </span>
            <span 
              className="px-2 py-1 rounded"
              style={{ 
                background: 'rgba(16, 185, 129, 0.1)',
                color: 'var(--color-success)'
              }}
            >
              {suggestion.weather_suitable.join(', ')}
            </span>
          </div>
        </div>

        {/* Confidence Score */}
        <div 
          className="px-3 py-1 rounded-full text-xs font-bold"
          style={{
            background: suggestion.confidence > 0.8 ? 'var(--color-success)' : 
                       suggestion.confidence > 0.6 ? 'var(--color-warning)' :
                       'var(--color-text-muted)',
            color: 'white'
          }}
        >
          {Math.round(suggestion.confidence * 100)}%
        </div>
      </div>

      {/* Items Preview */}
      <div className="flex gap-2 mb-3">
        {items.slice(0, 4).map(item => (
          <div
            key={item.id}
            className="w-12 h-12 rounded flex-shrink-0 overflow-hidden"
            style={{ background: item.color || 'var(--color-bg-hover)' }}
          >
            {item.image_url ? (
              <img 
                src={item.image_url} 
                alt={item.name}
                className="w-full h-full object-cover"
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-lg opacity-30">
                👕
              </div>
            )}
          </div>
        ))}
        {items.length > 4 && (
          <div 
            className="w-12 h-12 rounded flex items-center justify-center text-xs font-semibold"
            style={{ 
              background: 'var(--color-bg-hover)',
              color: 'var(--color-text-secondary)'
            }}
          >
            +{items.length - 4}
          </div>
        )}
      </div>

      {/* Reason */}
      <p 
        className="text-xs italic"
        style={{ color: 'var(--color-text-secondary)' }}
      >
        "{suggestion.reason}"
      </p>
    </div>
  );
}
