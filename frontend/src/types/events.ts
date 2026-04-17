export type StreamEvent =
  | {
      event: "block_create";
      block: { id: string; type: string; [key: string]: any };
    }
  | {
      event: "block_delta";
      block_id: string;
      delta: string;
    }
  | {
      event: "block_insert_after";
      after_block_id: string;
      block: { id: string; type: string; [key: string]: any };
    }
  | {
      event: "status";
      message: string;
    }
  | {
      event: "finalize";
      confidence: number;
    };
