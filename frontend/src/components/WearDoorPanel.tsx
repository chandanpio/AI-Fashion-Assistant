import { useState, useRef } from "react";

type WearImage = {
  id: string;
  name: string;
  url: string;
  groupId: string;
  uploadedAt: Date;
};

type Group = {
  id: string;
  name: string;
  color: string;
};

const DEFAULT_GROUPS: Group[] = [
  { id: "casual", name: "Casual Wear", color: "accent" },
  { id: "formal", name: "Formal Wear", color: "primary" },
  { id: "sports", name: "Sports Wear", color: "success" },
];

const getGroupColor = (color: string) => {
  const colors: Record<string, string> = {
    accent: 'var(--gradient-accent)',
    primary: 'linear-gradient(135deg, #111827, #374151)',
    success: 'linear-gradient(135deg, #10B981, #059669)',
    warning: 'linear-gradient(135deg, #F59E0B, #D97706)',
    error: 'linear-gradient(135deg, #EF4444, #DC2626)',
  };
  return colors[color] || colors.accent;
};

export function WearDoorPanel() {
  const [groups, setGroups] = useState<Group[]>(DEFAULT_GROUPS);
  const [images, setImages] = useState<WearImage[]>([]);
  const [selectedGroup, setSelectedGroup] = useState<string>("casual");
  const [isCreatingGroup, setIsCreatingGroup] = useState(false);
  const [newGroupName, setNewGroupName] = useState("");
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    setUploading(true);

    for (const file of Array.from(files)) {
      // Create preview URL
      const url = URL.createObjectURL(file);
      
      const newImage: WearImage = {
        id: `img-${Date.now()}-${Math.random()}`,
        name: file.name,
        url,
        groupId: selectedGroup,
        uploadedAt: new Date(),
      };

      // TODO: Upload to backend
      setImages((prev) => [...prev, newImage]);
    }

    setUploading(false);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleDeleteImage = (id: string) => {
    if (confirm("Are you sure you want to delete this image?")) {
      const image = images.find((img) => img.id === id);
      if (image) {
        URL.revokeObjectURL(image.url);
      }
      setImages((prev) => prev.filter((img) => img.id !== id));
    }
  };

  const handleCreateGroup = () => {
    if (!newGroupName.trim()) return;

    const colors = ["error", "warning", "accent", "primary", "success"];
    const randomColor = colors[Math.floor(Math.random() * colors.length)];

    const newGroup: Group = {
      id: `group-${Date.now()}`,
      name: newGroupName,
      color: randomColor,
    };

    setGroups((prev) => [...prev, newGroup]);
    setNewGroupName("");
    setIsCreatingGroup(false);
    setSelectedGroup(newGroup.id);
  };

  const handleDeleteGroup = (groupId: string) => {
    const groupImages = images.filter((img) => img.groupId === groupId);
    
    if (groupImages.length > 0) {
      if (!confirm(`This group contains ${groupImages.length} image(s). Delete anyway?`)) {
        return;
      }
    }

    // Delete all images in the group
    groupImages.forEach((img) => URL.revokeObjectURL(img.url));
    setImages((prev) => prev.filter((img) => img.groupId !== groupId));
    setGroups((prev) => prev.filter((g) => g.id !== groupId));

    // Select first remaining group
    const remainingGroups = groups.filter((g) => g.id !== groupId);
    if (remainingGroups.length > 0) {
      setSelectedGroup(remainingGroups[0].id);
    }
  };

  const filteredImages = images.filter((img) => img.groupId === selectedGroup);
  const currentGroup = groups.find((g) => g.id === selectedGroup);

  return (
    <div className="p-6 space-y-6">
      {/* Groups */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold uppercase tracking-wider" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>Wardrobe Categories</h3>
          <button
            onClick={() => setIsCreatingGroup(true)}
            className="text-xs font-medium flex items-center gap-1 px-3 py-1.5 rounded-lg transition-all hover:shadow-md"
            style={{ 
              color: 'var(--color-accent)',
              background: 'var(--color-bg-secondary)',
              fontFamily: 'var(--font-body)'
            }}
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            New Category
          </button>
        </div>

        {isCreatingGroup && (
          <div className="flex gap-2 animate-fadeInUp">
            <input
              type="text"
              value={newGroupName}
              onChange={(e) => setNewGroupName(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleCreateGroup()}
              placeholder="Category name..."
              className="flex-1 px-4 py-2.5 text-sm rounded-lg transition-all"
              style={{
                border: '1px solid var(--color-border-light)',
                background: 'var(--color-bg-surface)',
                color: 'var(--color-text-primary)',
                fontFamily: 'var(--font-body)'
              }}
              autoFocus
            />
            <button
              onClick={handleCreateGroup}
              className="btn-accent px-4 py-2.5 rounded-lg text-sm font-semibold text-white transition-all hover:shadow-lg"
              style={{ fontFamily: 'var(--font-body)' }}
            >
              Add
            </button>
            <button
              onClick={() => {
                setIsCreatingGroup(false);
                setNewGroupName("");
              }}
              className="px-4 py-2.5 rounded-lg text-sm font-medium transition-all"
              style={{
                background: 'var(--color-bg-secondary)',
                color: 'var(--color-text-secondary)',
                fontFamily: 'var(--font-body)'
              }}
            >
              Cancel
            </button>
          </div>
        )}

        <div className="flex flex-wrap gap-2.5">
          {groups.map((group) => (
            <div key={group.id} className="relative group/chip">
              <button
                onClick={() => setSelectedGroup(group.id)}
                className="px-5 py-2.5 rounded-full text-sm font-semibold transition-all hover:shadow-lg relative overflow-hidden"
                style={{
                  background: selectedGroup === group.id ? getGroupColor(group.color) : 'var(--color-bg-secondary)',
                  color: selectedGroup === group.id ? 'white' : 'var(--color-text-primary)',
                  fontFamily: 'var(--font-body)',
                  boxShadow: selectedGroup === group.id ? 'var(--shadow-md)' : 'none'
                }}
              >
                {group.name}
                <span className="ml-2 text-xs" style={{ opacity: 0.8 }}>
                  ({images.filter((img) => img.groupId === group.id).length})
                </span>
              </button>
              {groups.length > 1 && (
                <button
                  onClick={() => handleDeleteGroup(group.id)}
                  className="absolute -top-1 -right-1 w-5 h-5 rounded-full opacity-0 group-hover/chip:opacity-100 transition-all flex items-center justify-center hover:scale-110"
                  style={{ background: 'var(--color-error)', color: 'white', boxShadow: 'var(--shadow-md)' }}
                  aria-label="Delete group"
                >
                  <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Upload Area */}
      <div
        className="border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all hover:shadow-lg group"
        style={{ 
          borderColor: 'var(--color-accent)',
          background: 'linear-gradient(135deg, rgba(193, 154, 107, 0.05), rgba(193, 154, 107, 0.1))',
        }}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept="image/*"
          onChange={handleImageSelect}
          className="hidden"
        />
        <div className="flex flex-col items-center gap-3">
          <div className="w-16 h-16 rounded-2xl flex items-center justify-center transition-all group-hover:scale-110" style={{ background: 'var(--gradient-accent)' }}>
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
          </div>
          <div>
            <p className="font-semibold text-base mb-1" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-heading)' }}>
              {uploading ? "✨ Uploading..." : `Upload to ${currentGroup?.name}`}
            </p>
            <p className="text-xs" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>
              JPG, PNG, GIF, WebP • Drag & drop or click
            </p>
          </div>
        </div>
      </div>

      {/* Images Grid */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold uppercase tracking-wider" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>
            Gallery ({filteredImages.length})
          </h3>
          {filteredImages.length > 0 && (
            <button className="text-xs px-3 py-1.5 rounded-lg transition-all" style={{ background: 'var(--color-bg-secondary)', color: 'var(--color-accent)', fontWeight: 600 }}>
              View All
            </button>
          )}
        </div>

        {filteredImages.length === 0 ? (
          <div className="text-center py-16 rounded-xl" style={{ background: 'var(--color-bg-secondary)' }}>
            <div className="w-20 h-20 rounded-full mx-auto mb-4 flex items-center justify-center" style={{ background: 'linear-gradient(135deg, rgba(193, 154, 107, 0.1), rgba(193, 154, 107, 0.2))' }}>
              <svg className="w-10 h-10" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
            </div>
            <p className="text-sm font-medium" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>No images in this category</p>
            <p className="text-xs mt-1" style={{ color: 'var(--color-text-tertiary)' }}>Upload your first clothing item above</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-4">
            {filteredImages.map((image) => (
              <div
                key={image.id}
                className="relative aspect-square rounded-2xl overflow-hidden group card-fashion transition-all hover:scale-105"
                style={{ background: 'var(--color-bg-secondary)' }}
              >
                <img
                  src={image.url}
                  alt={image.name}
                  className="w-full h-full object-cover transition-all group-hover:scale-110"
                />
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-all flex items-center justify-center gap-2" style={{ background: 'linear-gradient(to top, rgba(0,0,0,0.7), rgba(0,0,0,0.3))' }}>
                  <button
                    onClick={() => handleDeleteImage(image.id)}
                    className="p-3 text-white rounded-xl transition-all hover:scale-110"
                    style={{ background: 'var(--color-error)', boxShadow: 'var(--shadow-lg)' }}
                    aria-label="Delete image"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
