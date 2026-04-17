import { useState } from "react";

type Props = {
  isOpen: boolean;
  onToggle: () => void;
  onOpenFileManager: () => void;
};

export function LeftSidebar({ isOpen, onToggle, onOpenFileManager }: Props) {
  const [userName] = useState("Demo User");
  const [userEmail] = useState("demo@example.com");

  return (
    <>
      {/* Overlay for mobile and desktop */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/20 backdrop-blur-sm z-40"
          onClick={onToggle}
        />
      )}

      {/* Sidebar - Toggleable on all screens */}
      <div
        className={`fixed left-0 top-0 h-screen w-72 shadow-xl z-50 transform transition-transform duration-300 flex flex-col ${
          isOpen ? "translate-x-0" : "-translate-x-full"
        }`}
        style={{ 
          background: 'var(--color-bg-surface)', 
          borderRight: '1px solid var(--color-border-light)' 
        }}
      >
        {/* Header - Fashion Style */}
        <div className="flex-shrink-0 px-4 py-4" style={{ borderBottom: '1px solid var(--color-border-light)' }}>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg flex items-center justify-center" style={{ background: 'var(--gradient-accent)' }}>
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
                </svg>
              </div>
              <div>
                <h2 className="text-sm font-bold leading-tight" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-heading)' }}>Fashion Assistant</h2>
                <p className="text-xs leading-tight" style={{ color: 'var(--color-text-secondary)' }}>AI-Powered Styling</p>
              </div>
            </div>
            <button
              onClick={onToggle}
              className="p-2 rounded-lg transition-colors"
              style={{ background: 'var(--color-bg-secondary)' }}
              aria-label="Close sidebar"
            >
              <svg className="w-5 h-5" style={{ color: 'var(--color-text-secondary)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        {/* Menu Items */}
        <div className="flex-1 overflow-y-auto py-4 min-h-0">
          <div className="px-3 space-y-1">
            {/* New Chat */}
            <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all text-left group hover:shadow-md" style={{ background: 'var(--color-bg-main)' }}>
              <div className="w-8 h-8 rounded-lg flex items-center justify-center transition-all" style={{ background: 'var(--color-bg-secondary)' }}>
                <svg className="w-4 h-4" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
              </div>
              <div className="flex-1">
                <div className="text-sm font-medium" style={{ color: 'var(--color-text-primary)' }}>New Chat</div>
                <div className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>Start fresh conversation</div>
              </div>
            </button>

            {/* File Manager */}
            <button
              onClick={onOpenFileManager}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all text-left group hover:shadow-md card-fashion"
            >
              <div className="w-8 h-8 rounded-lg flex items-center justify-center transition-all relative" style={{ background: 'var(--color-bg-secondary)' }}>
                <svg className="w-4 h-4" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                </svg>
                <div className="absolute -top-1 -right-1 w-3 h-3 rounded-full" style={{ background: 'var(--gradient-accent)' }}></div>
              </div>
              <div className="flex-1">
                <div className="text-sm font-medium" style={{ color: 'var(--color-text-primary)' }}>My Files</div>
                <div className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>Documents & Images</div>
              </div>
              <svg className="w-4 h-4 transition-colors" style={{ color: 'var(--color-text-secondary)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>

            {/* Fashion Navigation Section */}
            <div className="pt-6 pb-2">
              <h3 className="px-4 text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--color-text-secondary)' }}>
                Fashion Planning
              </h3>
            </div>

            {/* Trips */}
            <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all text-left group hover:shadow-md card-fashion">
              <div className="w-8 h-8 rounded-lg flex items-center justify-center transition-all" style={{ background: 'var(--color-bg-secondary)' }}>
                <svg className="w-4 h-4" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div className="flex-1">
                <div className="text-sm font-medium" style={{ color: 'var(--color-text-primary)' }}>Trips</div>
                <div className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>Upcoming travel plans</div>
              </div>
              <div className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold" style={{ background: 'var(--color-accent)', color: 'white' }}>
                3
              </div>
            </button>

            {/* Events */}
            <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all text-left group hover:shadow-md card-fashion">
              <div className="w-8 h-8 rounded-lg flex items-center justify-center transition-all" style={{ background: 'var(--color-bg-secondary)' }}>
                <svg className="w-4 h-4" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <div className="flex-1">
                <div className="text-sm font-medium" style={{ color: 'var(--color-text-primary)' }}>Events</div>
                <div className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>Occasions & meetings</div>
              </div>
              <div className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold" style={{ background: 'var(--color-success)', color: 'white' }}>
                7
              </div>
            </button>

            {/* Laundry */}
            <button className="w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all text-left group hover:shadow-md card-fashion">
              <div className="w-8 h-8 rounded-lg flex items-center justify-center transition-all" style={{ background: 'var(--color-bg-secondary)' }}>
                <svg className="w-4 h-4" style={{ color: 'var(--color-accent)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
              </div>
              <div className="flex-1">
                <div className="text-sm font-medium" style={{ color: 'var(--color-text-primary)' }}>Laundry</div>
                <div className="text-xs" style={{ color: 'var(--color-text-secondary)' }}>Manage laundry items</div>
              </div>
              <div className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold" style={{ background: 'var(--color-warning)', color: 'white' }}>
                12
              </div>
            </button>
          </div>
        </div>

        {/* Settings Section */}
        <div className="flex-shrink-0 p-3 space-y-1" style={{ borderTop: '1px solid var(--color-border-light)' }}>
          <button className="w-full flex items-center gap-3 px-4 py-2.5 rounded-lg transition-all text-left" style={{ background: 'var(--color-bg-main)' }}>
            <svg className="w-4 h-4" style={{ color: 'var(--color-text-secondary)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <span className="text-sm" style={{ color: 'var(--color-text-primary)' }}>Settings</span>
          </button>

          <button className="w-full flex items-center gap-3 px-4 py-2.5 rounded-lg transition-all text-left" style={{ background: 'var(--color-bg-main)' }}>
            <svg className="w-4 h-4" style={{ color: 'var(--color-text-secondary)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span className="text-sm" style={{ color: 'var(--color-text-primary)' }}>Help & Support</span>
          </button>
        </div>

        {/* User Profile */}
        <div className="flex-shrink-0 px-4 py-4" style={{ borderTop: '1px solid var(--color-border-light)' }}>
          <button className="w-full flex items-center gap-3 h-[44px] px-3 rounded-lg transition-all text-left group" style={{ background: 'var(--color-bg-main)' }}>
            <div className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0" style={{ background: 'var(--gradient-accent)' }}>
              <span className="text-white font-semibold text-xs">
                {userName.split(' ').map(n => n[0]).join('').toUpperCase()}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium truncate" style={{ color: 'var(--color-text-primary)' }}>{userName}</div>
              <div className="text-xs truncate" style={{ color: 'var(--color-text-secondary)' }}>{userEmail}</div>
            </div>
            <svg className="w-4 h-4 transition-colors flex-shrink-0" style={{ color: 'var(--color-text-secondary)' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 12h.01M12 12h.01M19 12h.01M6 12a1 1 0 11-2 0 1 1 0 012 0zm7 0a1 1 0 11-2 0 1 1 0 012 0zm7 0a1 1 0 11-2 0 1 1 0 012 0z" />
            </svg>
          </button>
        </div>
      </div>
    </>
  );
}
