

interface MobileBottomNavProps {
  onNavigate: (section: string) => void;
  currentSection: string;
}

/**
 * Mobile Bottom Navigation Component
 * Optimized for chat interface with quick action buttons
 */
export function MobileBottomNav({ onNavigate, currentSection }: MobileBottomNavProps) {
  const navItems = [
    { id: 'chat', label: 'Chat', icon: ChatIcon },
    { id: 'documents', label: 'Docs', icon: DocumentsIcon },
    { id: 'settings', label: 'Settings', icon: SettingsIcon },
    { id: 'profile', label: 'Profile', icon: ProfileIcon },
  ];

  return (
    <nav 
      className="fixed bottom-0 left-0 right-0 glass shadow-2xl md:hidden"
      style={{ 
        borderTop: '1px solid var(--color-border-light)',
        zIndex: 'var(--z-fixed)',
        padding: 'var(--space-2) 0'
      }}
    >
      <div className="flex items-center justify-around max-w-lg mx-auto px-4">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => onNavigate(item.id)}
            className="flex flex-col items-center justify-center gap-1 transition-all"
            style={{
              minWidth: '44px',
              minHeight: '44px',
              color: currentSection === item.id ? 'var(--color-accent)' : 'var(--color-text-secondary)',
            }}
            aria-label={item.label}
          >
            <item.icon isActive={currentSection === item.id} />
            <span className="text-xs font-medium" style={{ fontFamily: 'var(--font-body)' }}>
              {item.label}
            </span>
          </button>
        ))}
      </div>
    </nav>
  );
}

// Icon Components with 44px minimum tap target
function ChatIcon({ isActive }: { isActive: boolean }) {
  return (
    <svg 
      className="w-6 h-6" 
      fill={isActive ? "currentColor" : "none"} 
      stroke="currentColor" 
      viewBox="0 0 24 24" 
      strokeWidth={isActive ? 0 : 2}
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
    </svg>
  );
}

function DocumentsIcon({ isActive }: { isActive: boolean }) {
  return (
    <svg 
      className="w-6 h-6" 
      fill={isActive ? "currentColor" : "none"} 
      stroke="currentColor" 
      viewBox="0 0 24 24" 
      strokeWidth={isActive ? 0 : 2}
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
    </svg>
  );
}

function SettingsIcon({ isActive }: { isActive: boolean }) {
  return (
    <svg 
      className="w-6 h-6" 
      fill={isActive ? "currentColor" : "none"} 
      stroke="currentColor" 
      viewBox="0 0 24 24" 
      strokeWidth={isActive ? 0 : 2}
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
    </svg>
  );
}

function ProfileIcon({ isActive }: { isActive: boolean }) {
  return (
    <svg 
      className="w-6 h-6" 
      fill={isActive ? "currentColor" : "none"} 
      stroke="currentColor" 
      viewBox="0 0 24 24" 
      strokeWidth={isActive ? 0 : 2}
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
    </svg>
  );
}
