import type { Message } from "../types/message";

/**
 * MessageGrouping - Utilities for grouping consecutive messages by sender
 */

export type GroupedMessages = {
  messages: Message[];
  senderRole: "user" | "assistant";
};

/**
 * Groups consecutive messages from the same sender
 * Separates different senders and prevents large time gaps
 */
export function groupMessagesBySender(messages: Message[]): GroupedMessages[] {
  if (messages.length === 0) return [];

  const groups: GroupedMessages[] = [];
  const TIME_GAP_THRESHOLD = 5 * 60 * 1000; // 5 minutes in milliseconds

  let currentGroup: Message[] = [];
  let currentRole = messages[0].role;

  for (let i = 0; i < messages.length; i++) {
    const message = messages[i];
    const prevMessage = i > 0 ? messages[i - 1] : null;

    // Check if we should start a new group
    const senderChanged = message.role !== currentRole;
    // timestamp is now a number (milliseconds), not a Date object
    const timeSinceLastMessage = prevMessage 
      ? message.timestamp - prevMessage.timestamp
      : 0;
    const largTimeGap = timeSinceLastMessage > TIME_GAP_THRESHOLD;

    // If sender changed or large time gap, save current group and start new one
    if (senderChanged || largTimeGap) {
      if (currentGroup.length > 0) {
        groups.push({
          messages: currentGroup,
          senderRole: currentRole,
        });
      }
      currentGroup = [message];
      currentRole = message.role;
    } else {
      // Continue current group
      currentGroup.push(message);
    }
  }

  // Push final group
  if (currentGroup.length > 0) {
    groups.push({
      messages: currentGroup,
      senderRole: currentRole,
    });
  }

  return groups;
}
