import { useEffect, useRef, useState } from "react";
import { useChatStream } from "./hooks/useChatStream";
import { MessageGroup } from "./components/MessageGroup";
import { ChatInput } from "./components/ChatInput";
import { Sidebar } from "./components/Sidebar";
import { LeftSidebar } from "./components/LeftSidebar";
import { MobileBottomNav } from "./components/MobileBottomNav";
import { groupMessagesBySender } from "./utils/messageGrouping";

// Get greeting based on current time
const getGreeting = () => {
  const hour = new Date().getHours();
  if (hour < 12) return "Good Morning";
  if (hour < 18) return "Good Afternoon";
  return "Good Evening";
};

// Quick action capabilities
const QUICK_ACTIONS = [
  {
    icon: "👜",
    title: "Browse Wardrobe",
    description: "Explore your clothing collection",
    query: "Show me my wardrobe collection and help me organize it"
  },
  {
    icon: "👗",
    title: "Create an Outfit",
    description: "Get AI outfit suggestions",
    query: "Suggest 3 outfit combinations from my wardrobe for today"
  },
  {
    icon: "🌤️",
    title: "Weather Outfit",
    description: "Outfit for today's weather",
    query: "What should I wear based on today's weather?"
  },
  {
    icon: "✨",
    title: "Styling Tips",
    description: "Get personalized fashion advice",
    query: "Give me styling tips and fashion recommendations"
  },
  {
    icon: "🎯",
    title: "Color Match",
    description: "Find colors that match",
    query: "Show me items that match these colors"
  },
  {
    icon: "🧺",
    title: "Laundry Plan",
    description: "Manage laundry schedule",
    query: "Help me plan my laundry and clothing care"
  },
];

function App() {
  const { messages, startStream, isStreaming } = useChatStream();
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [rightSidebarOpen, setRightSidebarOpen] = useState(false); // Closed by default for cleaner view
  const [leftSidebarOpen, setLeftSidebarOpen] = useState(false); // Closed by default for cleaner view
  const [mobileSection, setMobileSection] = useState('chat');

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  function handleMobileNav(section: string) {
    setMobileSection(section);
    if (section === 'documents') {
      setRightSidebarOpen(true);
    } else if (section === 'settings' || section === 'profile') {
      setLeftSidebarOpen(true);
    }
  }

  return (
    <div className="flex h-screen overflow-hidden" style={{ background: 'var(--color-bg-main)' }}>
      {/* Left Sidebar */}
      <LeftSidebar
        isOpen={leftSidebarOpen}
        onToggle={() => setLeftSidebarOpen(!leftSidebarOpen)}
        onOpenFileManager={() => setRightSidebarOpen(true)}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col w-full lg:w-auto overflow-hidden">
        {/* Header - Fashion-centric design */}
        <header className="flex-shrink-0 px-3 sm:px-4 lg:px-6 py-2.5 sm:py-3 lg:py-2.5 glass shadow-lg sticky top-0" style={{ borderBottom: '1px solid var(--color-border-light)', zIndex: 'var(--z-sticky)' }}>
          <div className="flex items-center gap-2 sm:gap-3 lg:gap-4">
            {/* Toggle left sidebar button */}
            <button
              onClick={() => setLeftSidebarOpen(!leftSidebarOpen)}
              className="p-2.5 lg:p-2 rounded-lg hover:shadow-md transition-all flex-shrink-0"
              style={{ 
                background: 'var(--color-bg-surface)',
                color: 'var(--color-text-primary)',
                border: '1px solid var(--color-border-light)'
              }}
              aria-label="Toggle menu"
            >
              <svg className="w-5 h-5 lg:w-4 lg:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>

            <div className="flex items-center gap-2 sm:gap-3 lg:gap-4 flex-1 min-w-0">
              {/* Fashion icon with accent gradient */}
              <div className="w-9 h-9 sm:w-10 sm:h-10 lg:w-11 lg:h-11 rounded-xl flex items-center justify-center shadow-md flex-shrink-0" style={{ background: 'var(--gradient-accent)' }}>
                <svg className="w-5 h-5 sm:w-5.5 sm:h-5.5 lg:w-6 lg:h-6" fill="none" stroke="white" viewBox="0 0 24 24" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
                </svg>
              </div>
              <div className="min-w-0">
                <h1 className="text-base sm:text-lg lg:text-xl font-bold gradient-text leading-tight truncate" style={{ fontFamily: 'var(--font-heading)' }}>
                  AI Fashion Assistant
                </h1>
                <p className="text-xs hidden sm:block leading-tight" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>
                  Your intelligent styling companion ✨
                </p>
              </div>
            </div>
            
            {/* Toggle right sidebar button (Wardrobe) */}
            <button
              onClick={() => setRightSidebarOpen(!rightSidebarOpen)}
              className="p-2.5 lg:p-2 rounded-lg hover:shadow-md transition-all flex-shrink-0"
              style={{ 
                background: 'var(--color-bg-surface)',
                color: 'var(--color-text-primary)',
                border: '1px solid var(--color-border-light)'
              }}
              aria-label="Toggle wardrobe"
            >
              <svg className="w-5 h-5 lg:w-4 lg:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
              </svg>
            </button>
          </div>
        </header>

      {/* Messages Area - with mobile bottom padding for nav */}
      <main className="flex-1 overflow-y-auto flex flex-col">
        <div className="max-w-3xl w-full mx-auto px-3 sm:px-4 lg:px-6 py-4 sm:py-5 lg:py-4 space-y-2 sm:space-y-3 lg:space-y-4 md:pb-0 pb-24 lg:pb-0 flex-1">
          {messages.length === 0 ? (
            // Empty state - Time-based greeting with quick action capabilities
            <div className="flex flex-col items-center justify-start w-full text-center px-4 py-6 lg:py-4 space-y-6 lg:space-y-5 overflow-y-auto pb-24 md:pb-6 lg:pb-8">
              {/* Greeting Section */}
              <div className="space-y-3 lg:space-y-2 animate-fadeInUp w-full flex-shrink-0">
                <div className="w-16 h-16 lg:w-14 lg:h-14 rounded-2xl flex items-center justify-center mx-auto shadow-2xl animate-pulseGlow" style={{ background: 'var(--gradient-accent)' }}>
                  <svg className="w-8 h-8 lg:w-7 lg:h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="1.5">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
                  </svg>
                </div>
                <h2 className="text-2xl sm:text-3xl lg:text-2xl font-bold" style={{ fontFamily: 'var(--font-heading)', color: 'var(--color-text-primary)' }}>
                  {getGreeting()}! 👋
                </h2>
                <p className="text-sm lg:text-xs" style={{ color: 'var(--color-text-secondary)', fontFamily: 'var(--font-body)' }}>
                  Ready to style your wardrobe? Pick an action below.
                </p>
              </div>

              {/* Quick Action Cards - with vertical scrolling support */}
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-2 lg:grid-cols-3 gap-2.5 sm:gap-3 md:gap-3 lg:gap-3 max-w-3xl w-full animate-slideInRight">
                {QUICK_ACTIONS.map((action, idx) => (
                  <button
                    key={idx}
                    onClick={() => startStream(action.query)}
                    disabled={isStreaming}
                    className="text-center p-3 sm:p-4 lg:p-4 rounded-xl transition-all group shadow-md hover:shadow-xl hover:scale-105 card-fashion flex flex-col items-center gap-2 sm:gap-2 lg:gap-2 min-h-0"
                    style={{ 
                      borderColor: 'var(--color-border-light)',
                      background: 'var(--color-bg-surface)'
                    }}
                  >
                    <div className="text-3xl sm:text-4xl lg:text-4xl group-hover:scale-125 transition-transform flex-shrink-0">{action.icon}</div>
                    <div className="font-semibold text-xs sm:text-sm lg:text-sm line-clamp-2" style={{ color: 'var(--color-text-primary)', fontFamily: 'var(--font-body)' }}>
                      {action.title}
                    </div>
                    <div className="text-xs leading-tight line-clamp-2" style={{ color: 'var(--color-text-secondary)' }}>
                      {action.description}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            // Messages list - grouped by sender
            <>
              {groupMessagesBySender(messages).map((group, groupIdx) => (
                <div key={`group-${groupIdx}`} className="animate-fadeInUp" style={{ animationDelay: `${groupIdx * 0.05}s` }}>
                  <MessageGroup messages={group.messages} senderRole={group.senderRole} />
                </div>
              ))}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>
      </main>

        {/* Input Footer - Fixed on mobile */}
        <footer className="flex-shrink-0 px-3 sm:px-4 lg:px-6 py-2.5 sm:py-3 lg:py-2 glass shadow-2xl fixed bottom-12 md:bottom-0 left-0 right-0 md:relative" style={{ borderTop: '1px solid var(--color-border-light)', zIndex: 'var(--z-sticky)' }}>
          <div className="max-w-3xl mx-auto w-full">
            <ChatInput onSend={(query) => startStream(query)} disabled={isStreaming} />
          </div>
        </footer>
      </div>

      {/* Right Sidebar for Files */}
      <Sidebar isOpen={rightSidebarOpen} onClose={() => setRightSidebarOpen(false)} />
      
      {/* Mobile Bottom Navigation - Only visible on mobile */}
      <MobileBottomNav 
        currentSection={mobileSection} 
        onNavigate={handleMobileNav}
      />
    </div>
  );
}

export default App;