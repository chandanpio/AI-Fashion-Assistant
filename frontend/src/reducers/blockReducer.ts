import type { Block } from "../types/blocks";

type Action =
  | { type: "BLOCK_CREATE"; block: Block }
  | { type: "BLOCK_DELTA"; blockId: string; delta: string }
  | { type: "BLOCK_INSERT_AFTER"; afterId: string; block: Block }
  | { type: "RESET" };

export function blockReducer(state: Block[], action: Action): Block[] {
  switch (action.type) {
    case "RESET":
      return [];

    case "BLOCK_CREATE":
      // Validate block has required ID
      if (!action.block.id) {
        console.error("⚠️ Block created without ID:", action.block);
      }
      console.log(`📥 blockReducer BLOCK_CREATE:`, {
        type: action.block.type,
        id: action.block.id,
        hasContent: "content" in action.block,
        contentLength: "content" in action.block ? (action.block as any).content.length : "N/A",
        contentPreview: "content" in action.block ? (action.block as any).content.substring(0, 100) : "N/A"
      });
      return [...state, action.block];

    case "BLOCK_DELTA":
      // Only text blocks support delta updates
      return state.map((block) =>
        block.id === action.blockId && (block.type === "text" || block.type === "markdown")
          ? { 
              ...block, 
              [block.type === "text" ? "text" : "content"]: 
                (block.type === "text" ? (block as any).text : (block as any).content) + action.delta 
            }
          : block
      );

    case "BLOCK_INSERT_AFTER": {
      const index = state.findIndex((b) => b.id === action.afterId);
      if (index === -1) {
        console.warn(`⚠️ Could not find block to insert after: ${action.afterId}`);
        return state;
      }

      const newState = [...state];
      newState.splice(index + 1, 0, action.block);
      return newState;
    }

    default:
      return state;
  }
}
