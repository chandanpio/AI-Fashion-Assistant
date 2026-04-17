import { useState } from "react";
// import { DocumentsPanel } from "./DocumentsPanel";
// Commented out for wardrobe-centric design
import { WearDoorPanel } from "./WearDoorPanel";

type Props = {
  isOpen: boolean;
  onClose: () => void;
};

type TabType = "weardoor"; // "documents" | "weardoor" - documents hidden for wardrobe focus

export function Sidebar({ isOpen, onClose }: Props) {
  const [activeTab, setActiveTab] = useState<TabType>("weardoor"); // Default to wardrobe

  return (
    <>
      {/* Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/20 backdrop-blur-sm z-40"
          onClick={onClose}
        />
      )}

      {/* Sidebar - Toggleable on all screens */}
      <div
        className={`fixed right-0 top-0 h-full w-96 shadow-2xl z-50 transform transition-transform duration-300 flex flex-col ${
          isOpen ? "translate-x-0" : "translate-x-full"
        }`}
        style={{ 
          background: 'var(--color-bg-surface)', 
          borderLeft: '1px solid var(--color-border-light)' 
        }}
      >
        {/* Header - Fashion Style */}
        <div className="flex-shrink-0 px-6 py-4" style={{ borderBottom: '1px solid var(--color-border-light)', background: 'var(--color-bg-secondary)' }}>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-heading)' }}>Wardrobe Panel</h2>
            <button
              onClick={onClose}
              className="p-2 rounded-lg transition-colors"
              style={{ background: 'var(--color-bg-main)' }}
              aria-label="Close sidebar"
            >
              <svg className="w-5 h-5" style={{ color: 'var(--color-text-secondary)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          {/* Tabs - Documents hidden for wardrobe-centric design */}
          <div className="flex gap-2">
            {/* Documents tab commented out */}
            {/* <button
              onClick={() => setActiveTab("documents")}
              className="flex-1 px-4 py-2 rounded-lg font-medium text-sm transition-all shadow-sm"
              style={{
                background: activeTab === "documents" ? 'var(--gradient-accent)' : 'var(--color-bg-surface)',
                color: activeTab === "documents" ? 'white' : 'var(--color-text-secondary)',
                border: activeTab === "documents" ? 'none' : '1px solid var(--color-border-light)'
              }}
            >
              📄 Documents
            </button> */}
            
            {/* Wardrobe tab - Full width */}
            <button
              onClick={() => setActiveTab("weardoor")}
              className="flex-1 px-4 py-2 rounded-lg font-medium text-sm transition-all shadow-sm"
              style={{
                background: activeTab === "weardoor" ? 'var(--gradient-accent)' : 'var(--color-bg-surface)',
                color: activeTab === "weardoor" ? 'white' : 'var(--color-text-secondary)',
                border: activeTab === "weardoor" ? 'none' : '1px solid var(--color-border-light)'
              }}
            >
              👔 Wardrobe
            </button>
          </div>
        </div>

        {/* Content - Wardrobe Only */}
        <div className="flex-1 overflow-y-auto">
          <WearDoorPanel />
          {/* activeTab === "documents" ? <DocumentsPanel /> : <WearDoorPanel /> - Documents hidden */}
        </div>
      </div>
    </>
  );
}
