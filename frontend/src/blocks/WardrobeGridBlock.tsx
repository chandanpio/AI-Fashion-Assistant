import { useState, useMemo } from "react";
import type { WardrobeGridBlock as WardrobeGridBlockType, FashionItem } from "../types/blocks";

type Props = Omit<WardrobeGridBlockType, 'id' | 'type'>;

/**
 * Wardrobe Grid Block Component
 * Displays user's clothing items in a filterable, beautiful grid layout
 */
export function WardrobeGridBlock({ items, filters, view_mode = 'grid', total_count }: Props) {
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [selectedStatus, setSelectedStatus] = useState<string>('all');
  const [selectedSeason, setSelectedSeason] = useState<string>('all');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>(view_mode);

  // Filter items based on selected filters
  const filteredItems = useMemo(() => {
    return items.filter(item => {
      if (selectedCategory !== 'all' && item.category !== selectedCategory) return false;
      if (selectedStatus !== 'all' && item.status !== selectedStatus) return false;
      if (selectedSeason !== 'all' && !item.season.includes(selectedSeason)) return false;
      return true;
    });
  }, [items, selectedCategory, selectedStatus, selectedSeason]);

  // Get unique categories, statuses, seasons
  const categories = useMemo(() => 
    ['all', ...new Set(items.map(i => i.category))], [items]
  );
  
  const statuses = useMemo(() => 
    ['all', ...new Set(items.map(i => i.status))], [items]
  );
  
  const seasons = useMemo(() => {
    const allSeasons = items.flatMap(i => i.season);
    return ['all', ...new Set(allSeasons)];
  }, [items]);

  return (
    <div 
      className="rounded-2xl p-6 shadow-lg"
      style={{ 
        background: 'var(--color-bg-surface)',
        border: '1px solid var(--color-border-light)'
      }}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 
            className="text-2xl font-bold mb-1"
            style={{ 
              fontFamily: 'var(--font-heading)',
              color: 'var(--color-text-primary)'
            }}
          >
            My Wardrobe
          </h3>
          <p 
            className="text-sm"
            style={{ color: 'var(--color-text-secondary)' }}
          >
            {filteredItems.length} of {total_count} items
          </p>
        </div>

        {/* View Mode Toggle */}
        <div 
          className="flex gap-2 p-1 rounded-lg"
          style={{ background: 'var(--color-bg-hover)' }}
        >
          <button
            onClick={() => setViewMode('grid')}
            className="px-3 py-2 rounded transition-all"
            style={{
              background: viewMode === 'grid' ? 'var(--gradient-accent)' : 'transparent',
              color: viewMode === 'grid' ? 'white' : 'var(--color-text-secondary)',
              fontFamily: 'var(--font-body)',
            }}
          >
            Grid
          </button>
          <button
            onClick={() => setViewMode('list')}
            className="px-3 py-2 rounded transition-all"
            style={{
              background: viewMode === 'list' ? 'var(--gradient-accent)' : 'transparent',
              color: viewMode === 'list' ? 'white' : 'var(--color-text-secondary)',
              fontFamily: 'var(--font-body)',
            }}
          >
            List
          </button>
        </div>
      </div>

      {/* Filters */}
      {filters.length > 0 && (
        <div className="flex flex-wrap gap-3 mb-6 pb-6" style={{ borderBottom: '1px solid var(--color-border-light)' }}>
          {/* Category Filter */}
          {filters.includes('category') && (
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="px-4 py-2 rounded-lg border transition-all"
              style={{
                borderColor: 'var(--color-border-light)',
                background: 'var(--color-bg-surface)',
                color: 'var(--color-text-primary)',
                fontFamily: 'var(--font-body)',
                minWidth: '120px'
              }}
            >
              {categories.map(cat => (
                <option key={cat} value={cat}>
                  {cat === 'all' ? 'All Categories' : cat.charAt(0).toUpperCase() + cat.slice(1)}
                </option>
              ))}
            </select>
          )}

          {/* Status Filter */}
          {filters.includes('status') && (
            <select
              value={selectedStatus}
              onChange={(e) => setSelectedStatus(e.target.value)}
              className="px-4 py-2 rounded-lg border transition-all"
              style={{
                borderColor: 'var(--color-border-light)',
                background: 'var(--color-bg-surface)',
                color: 'var(--color-text-primary)',
                fontFamily: 'var(--font-body)',
                minWidth: '120px'
              }}
            >
              {statuses.map(status => (
                <option key={status} value={status}>
                  {status === 'all' ? 'All Status' : status.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
                </option>
              ))}
            </select>
          )}

          {/* Season Filter */}
          {filters.includes('season') && (
            <select
              value={selectedSeason}
              onChange={(e) => setSelectedSeason(e.target.value)}
              className="px-4 py-2 rounded-lg border transition-all"
              style={{
                borderColor: 'var(--color-border-light)',
                background: 'var(--color-bg-surface)',
                color: 'var(--color-text-primary)',
                fontFamily: 'var(--font-body)',
                minWidth: '120px'
              }}
            >
              {seasons.map(season => (
                <option key={season} value={season}>
                  {season === 'all' ? 'All Seasons' : season.charAt(0).toUpperCase() + season.slice(1)}
                </option>
              ))}
            </select>
          )}
        </div>
      )}

      {/* Items Grid/List */}
      {viewMode === 'grid' ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {filteredItems.map(item => (
            <WardrobeItemCard key={item.id} item={item} />
          ))}
        </div>
      ) : (
        <div className="space-y-3">
          {filteredItems.map(item => (
            <WardrobeItemRow key={item.id} item={item} />
          ))}
        </div>
      )}

      {/* Empty State */}
      {filteredItems.length === 0 && (
        <div className="text-center py-16">
          <div 
            className="text-6xl mb-4 opacity-20"
            style={{ fontFamily: 'var(--font-heading)' }}
          >
            👗
          </div>
          <p 
            className="text-lg"
            style={{ 
              color: 'var(--color-text-secondary)',
              fontFamily: 'var(--font-body)'
            }}
          >
            No items match your filters
          </p>
        </div>
      )}
    </div>
  );
}

/**
 * Individual wardrobe item card (grid view)
 */
function WardrobeItemCard({ item }: { item: FashionItem }) {
  return (
    <div 
      className="rounded-xl overflow-hidden shadow-md hover:shadow-xl transition-all cursor-pointer transform hover:scale-105 card-fashion"
      style={{
        background: 'var(--color-bg-surface)',
        border: '1px solid var(--color-border-light)'
      }}
    >
      {/* Image */}
      <div 
        className="aspect-square relative overflow-hidden"
        style={{ background: item.color || 'var(--color-bg-hover)' }}
      >
        {item.image_url ? (
          <img 
            src={item.image_url} 
            alt={item.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-4xl opacity-30">
            👕
          </div>
        )}
        
        {/* Status Badge */}
        <div 
          className="absolute top-2 right-2 px-2 py-1 rounded-full text-xs font-semibold"
          style={{
            background: item.status === 'available' ? 'var(--color-success)' : 
                       item.status === 'in_laundry' ? 'var(--color-warning)' :
                       'var(--color-error)',
            color: 'white',
            fontFamily: 'var(--font-body)'
          }}
        >
          {item.status === 'available' ? '✓' : item.status === 'in_laundry' ? '🧺' : '❌'}
        </div>
      </div>

      {/* Info */}
      <div className="p-3">
        <h4 
          className="font-semibold text-sm mb-1 truncate"
          style={{ 
            color: 'var(--color-text-primary)',
            fontFamily: 'var(--font-body)'
          }}
        >
          {item.name}
        </h4>
        <p 
          className="text-xs capitalize"
          style={{ color: 'var(--color-text-secondary)' }}
        >
          {item.category}
        </p>
        {item.last_worn && (
          <p 
            className="text-xs mt-1"
            style={{ color: 'var(--color-text-muted)' }}
          >
            Last worn: {new Date(item.last_worn).toLocaleDateString()}
          </p>
        )}
      </div>
    </div>
  );
}

/**
 * Individual wardrobe item row (list view)
 */
function WardrobeItemRow({ item }: { item: FashionItem }) {
  return (
    <div 
      className="flex items-center gap-4 p-4 rounded-xl hover:shadow-md transition-all card-fashion"
      style={{
        background: 'var(--color-bg-surface)',
        border: '1px solid var(--color-border-light)'
      }}
    >
      {/* Thumbnail */}
      <div 
        className="w-16 h-16 rounded-lg overflow-hidden flex-shrink-0"
        style={{ background: item.color || 'var(--color-bg-hover)' }}
      >
        {item.image_url ? (
          <img 
            src={item.image_url} 
            alt={item.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-2xl opacity-30">
            👕
          </div>
        )}
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0">
        <h4 
          className="font-semibold mb-1"
          style={{ 
            color: 'var(--color-text-primary)',
            fontFamily: 'var(--font-body)'
          }}
        >
          {item.name}
        </h4>
        <div className="flex flex-wrap gap-2 text-xs">
          <span 
            className="px-2 py-1 rounded"
            style={{ 
              background: 'var(--color-bg-hover)',
              color: 'var(--color-text-secondary)'
            }}
          >
            {item.category}
          </span>
          <span 
            className="px-2 py-1 rounded"
            style={{ 
              background: 'var(--color-bg-hover)',
              color: 'var(--color-text-secondary)'
            }}
          >
            {item.season.join(', ')}
          </span>
          {item.last_worn && (
            <span style={{ color: 'var(--color-text-muted)' }}>
              Last: {new Date(item.last_worn).toLocaleDateString()}
            </span>
          )}
        </div>
      </div>

      {/* Status Badge */}
      <div 
        className="px-4 py-2 rounded-lg text-sm font-semibold flex-shrink-0"
        style={{
          background: item.status === 'available' ? 'rgba(16, 185, 129, 0.1)' : 
                     item.status === 'in_laundry' ? 'rgba(245, 158, 11, 0.1)' :
                     'rgba(239, 68, 68, 0.1)',
          color: item.status === 'available' ? 'var(--color-success)' : 
                 item.status === 'in_laundry' ? 'var(--color-warning)' :
                 'var(--color-error)',
          fontFamily: 'var(--font-body)'
        }}
      >
        {item.status.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
      </div>
    </div>
  );
}
