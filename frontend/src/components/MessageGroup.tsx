import type { Message } from "../types/message";
import { AssistantMessage } from "./AssistantMessage";
import { UserMessage } from "./UserMessage";

type Props = {
  messages: Message[];
  senderRole: "user" | "assistant";
};

/**
 * MessageGroup - Groups consecutive messages from the same sender
 * Shows avatar only at the start of each group
 * Separates groups with appropriate spacing (rhythmic 12/18/20px)
 */
export function MessageGroup({ messages, senderRole }: Props) {
  return (
    <div className={`message-group flex ${senderRole === "user" ? "justify-end" : "justify-start"} animate-fadeInUp group`}>
      {/* Assistant message group with avatar on desktop */}
      {senderRole === "assistant" && (
        <div className="flex gap-3 w-full">
          {/* Avatar - shown once per group on desktop, hidden on mobile */}
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 via-purple-500 to-indigo-600 flex items-center justify-center flex-shrink-0 shadow-lg ring-2 ring-blue-200/50 hidden sm:flex">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>

          {/* Messages container */}
          <div className="flex flex-col gap-2 flex-1 sm:flex-initial">
            {messages.map((message, index) => (
              <AssistantMessage 
                key={message.id} 
                message={message} 
                isFirstInGroup={index === 0}
              />
            ))}
          </div>
        </div>
      )}

      {/* User messages - right aligned, constrained width */}
      {senderRole === "user" && (
        <div className="flex flex-col gap-2 max-w-xs sm:max-w-sm lg:max-w-md">
          {messages.map((message) => (
            <UserMessage key={message.id} message={message} />
          ))}
        </div>
      )}
    </div>
  );
}
