
import { useState, useRef } from "react";

type Document = {
  id: string;
  name: string;
  size: number;
  uploadedAt: Date;
  type: string;
  categoryId: string;
};

type Category = {
  id: string;
  name: string;
  color: string;
};

const DEFAULT_CATEGORIES: Category[] = [
  { id: "general", name: "General", color: "primary" },
  { id: "office", name: "Office Documents", color: "accent" },
  { id: "personal", name: "Personal", color: "success" },
];

const getCategoryColor = (color: string) => {
  const colors: Record<string, string> = {
    accent: 'var(--gradient-accent)',
    primary: 'linear-gradient(135deg, #111827, #374151)',
    success: 'linear-gradient(135deg, #10B981, #059669)',
    warning: 'linear-gradient(135deg, #F59E0B, #D97706)',
    error: 'linear-gradient(135deg, #EF4444, #DC2626)',
  };
  return colors[color] || colors.accent;
};

export function DocumentsPanel() {
  const [categories, setCategories] = useState<Category[]>(DEFAULT_CATEGORIES);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("general");
  const [isCreatingCategory, setIsCreatingCategory] = useState(false);
  const [newCategoryName, setNewCategoryName] = useState("");
  const [uploading, setUploading] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    setSelectedFiles(Array.from(files));
  };

  const handleRemoveFile = (index: number) => {
    setSelectedFiles((prev) => prev.filter((_, i) => i !== index));
  };

  // This will be called when user clicks 'Upload and Analyze'
  const handleUploadAndAnalyze = async () => {
    if (selectedFiles.length === 0) return;
    setUploading(true);
    // TODO: Replace with actual API call to upload/analyze
    for (const file of selectedFiles) {
      const newDoc: Document = {
        id: `doc-${Date.now()}-${Math.random()}`,
        name: file.name,
        size: file.size,
        uploadedAt: new Date(),
        type: file.type,
        categoryId: selectedCategory,
      };
      setDocuments((prev) => [...prev, newDoc]);
    }
    setUploading(false);
    setSelectedFiles([]);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleDelete = (id: string) => {
    if (confirm("Are you sure you want to delete this document?")) {
      // TODO: Delete from backend
      setDocuments((prev) => prev.filter((doc) => doc.id !== id));
    }
  };

  const handleCreateCategory = () => {
    if (!newCategoryName.trim()) return;

    const colors = ["error", "warning", "accent", "primary", "success"];
    const randomColor = colors[Math.floor(Math.random() * colors.length)];

    const newCategory: Category = {
      id: `category-${Date.now()}`,
      name: newCategoryName,
      color: randomColor,
    };

    setCategories((prev) => [...prev, newCategory]);
    setNewCategoryName("");
    setIsCreatingCategory(false);
    setSelectedCategory(newCategory.id);
  };

  const handleDeleteCategory = (categoryId: string) => {
    const categoryDocs = documents.filter((doc) => doc.categoryId === categoryId);
    
    if (categoryDocs.length > 0) {
      if (!confirm(`This category contains ${categoryDocs.length} document(s). Delete anyway?`)) {
        return;
      }
    }

    // Delete all documents in the category
    setDocuments((prev) => prev.filter((doc) => doc.categoryId !== categoryId));
    setCategories((prev) => prev.filter((c) => c.id !== categoryId));

    // Select first remaining category
    const remainingCategories = categories.filter((c) => c.id !== categoryId);
    if (remainingCategories.length > 0) {
      setSelectedCategory(remainingCategories[0].id);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
  };

  const getFileIcon = (type: string) => {
    if (type.includes("pdf")) return "📕";
    if (type.includes("word") || type.includes("document")) return "📘";
    if (type.includes("text")) return "📄";
    if (type.includes("spreadsheet") || type.includes("excel")) return "📊";
    return "📎";
  };

  const filteredDocuments = documents.filter((doc) => doc.categoryId === selectedCategory);
  const currentCategory = categories.find((c) => c.id === selectedCategory);

  return (
    <div className="p-6 space-y-6">
      {/* Categories */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold uppercase tracking-wider" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>Document Collections</h3>
          <button
            onClick={() => setIsCreatingCategory(true)}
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
            Add Collection
          </button>
        </div>

        {isCreatingCategory && (
          <div className="flex gap-2 animate-fadeInUp">
            <input
              type="text"
              value={newCategoryName}
              onChange={(e) => setNewCategoryName(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleCreateCategory()}
              placeholder="Collection name..."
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
              onClick={handleCreateCategory}
              className="btn-accent px-4 py-2.5 rounded-lg text-sm font-semibold text-white transition-all hover:shadow-lg"
              style={{ fontFamily: 'var(--font-body)' }}
            >
              Add
            </button>
            <button
              onClick={() => {
                setIsCreatingCategory(false);
                setNewCategoryName("");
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
          {categories.map((category) => (
            <div key={category.id} className="relative group/chip">
              <button
                onClick={() => setSelectedCategory(category.id)}
                className="px-5 py-2.5 rounded-full text-sm font-semibold transition-all hover:shadow-lg"
                style={{
                  background: selectedCategory === category.id ? getCategoryColor(category.color) : 'var(--color-bg-secondary)',
                  color: selectedCategory === category.id ? 'white' : 'var(--color-text-primary)',
                  fontFamily: 'var(--font-body)',
                  boxShadow: selectedCategory === category.id ? 'var(--shadow-md)' : 'none'
                }}
              >
                {category.name}
                <span className="ml-2 text-xs" style={{ opacity: 0.8 }}>
                  ({documents.filter((doc) => doc.categoryId === category.id).length})
                </span>
              </button>
              {categories.length > 1 && (
                <button
                  onClick={() => handleDeleteCategory(category.id)}
                  className="absolute -top-1 -right-1 w-5 h-5 rounded-full opacity-0 group-hover/chip:opacity-100 transition-all flex items-center justify-center hover:scale-110"
                  style={{ background: 'var(--color-error)', color: 'white', boxShadow: 'var(--shadow-md)' }}
                  aria-label="Delete collection"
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
          accept=".pdf,.doc,.docx,.txt,.csv,.xlsx"
          onChange={handleFileSelect}
          className="hidden"
        />
        <div className="flex flex-col items-center gap-3">
          <div className="w-16 h-16 rounded-2xl flex items-center justify-center transition-all group-hover:scale-110" style={{ background: 'var(--gradient-accent)' }}>
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
          </div>
          <div>
            <p className="font-semibold text-base mb-1" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-heading)' }}>
              {uploading ? "📤 Uploading..." : selectedFiles.length > 0 ? "Add more files" : `Upload to ${currentCategory?.name}`}
            </p>
            <p className="text-xs" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>
              PDF, DOC, DOCX, TXT, CSV, XLSX • Drag & drop or click
            </p>
          </div>
        </div>
      </div>

      {/* Selected Files Preview */}
      {selectedFiles.length > 0 && (
        <div className="space-y-4 animate-fadeInUp">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold uppercase tracking-wider" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>Selected Files ({selectedFiles.length})</h3>
            <div className="flex items-center gap-2 text-xs">
              <span style={{ color: 'var(--color-text-secondary)' }}>Uploading to:</span>
              <span className="px-3 py-1 rounded-full text-white font-semibold" style={{ background: getCategoryColor(currentCategory?.color || 'accent'), fontFamily: 'var(--font-body)' }}>
                {currentCategory?.name}
              </span>
            </div>
          </div>
          <div className="space-y-2 max-h-60 overflow-y-auto">
            {selectedFiles.map((file, index) => (
              <div
                key={file.name}
                className="flex items-center gap-3 p-3 rounded-xl transition-all group card-fashion"
                style={{ background: 'var(--color-bg-surface)' }}
              >
                <span className="text-2xl flex-shrink-0">
                  {getFileIcon(file.type)}
                </span>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-sm truncate" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-body)' }}>
                    {file.name}
                  </p>
                  <p className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>
                    {formatFileSize(file.size)}
                  </p>
                </div>
                <button
                  onClick={() => handleRemoveFile(index)}
                  className="flex-shrink-0 p-2 rounded-lg transition-all hover:scale-110"
                  style={{ color: 'var(--color-text-secondary)', background: 'var(--color-bg-secondary)' }}
                  aria-label="Remove file"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            ))}
          </div>
          <button
            onClick={handleUploadAndAnalyze}
            disabled={uploading}
            className="w-full px-6 py-3.5 rounded-xl font-semibold text-white shadow-lg transition-all hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed btn-accent"
            style={{ fontFamily: 'var(--font-heading)' }}
          >
            {uploading ? (
              <>
                <svg className="w-5 h-5 animate-spin inline mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                Uploading and Analyzing...
              </>
            ) : (
              <>Upload and Analyze {selectedFiles.length} file(s)</>
            )}
          </button>
        </div>
      )}

      {/* Documents List */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold uppercase tracking-wider" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>
            Documents ({filteredDocuments.length})
          </h3>
          {filteredDocuments.length > 0 && (
            <button
              onClick={() => {
                if (confirm(`Delete all documents in ${currentCategory?.name}?`)) {
                  setDocuments((prev) => prev.filter((doc) => doc.categoryId !== selectedCategory));
                }
              }}
              className="text-xs px-3 py-1.5 rounded-lg transition-all font-semibold"
              style={{ color: 'var(--color-error)', background: 'var(--color-bg-secondary)' }}
            >
              Clear Category
            </button>
          )}
        </div>

        {filteredDocuments.length === 0 ? (
          <div className="text-center py-16 rounded-xl" style={{ background: 'var(--color-bg-secondary)' }}>
            <div className="w-20 h-20 rounded-full mx-auto mb-4 flex items-center justify-center" style={{ background: 'linear-gradient(135deg, rgba(193, 154, 107, 0.1), rgba(193, 154, 107, 0.2))' }}>
              <svg className="w-10 h-10" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <p className="text-sm font-medium" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>No documents in this collection</p>
            <p className="text-xs mt-1" style={{ color: 'var(--color-text-tertiary)' }}>Upload your first document above</p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredDocuments.map((doc) => (
              <div
                key={doc.id}
                className="flex items-start gap-3 p-4 rounded-xl transition-all group card-fashion hover:scale-[1.02]"
                style={{ background: 'var(--color-bg-surface)' }}
              >
                <span className="text-2xl flex-shrink-0 mt-1">
                  {getFileIcon(doc.type)}
                </span>
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-sm truncate mb-1" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-body)' }}>
                    {doc.name}
                  </p>
                  <p className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>
                    {formatFileSize(doc.size)} • {doc.uploadedAt.toLocaleDateString()}
                  </p>
                </div>
                <button
                  onClick={() => handleDelete(doc.id)}
                  className="flex-shrink-0 p-2 rounded-lg transition-all opacity-0 group-hover:opacity-100 hover:scale-110"
                  style={{ background: 'var(--color-bg-secondary)', color: 'var(--color-error)' }}
                  aria-label="Delete document"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
