import type { SessionMemoryItemRecord } from "./session-memory-contracts.js";

export interface SessionContextPreview {
  session_id: string;
  system_instruction_tokens: number;
  task_context_tokens: number;
  memory_tokens: number;
  memory_budget_tokens: number;
  summary_tokens: number;
  recent_history_tokens: number;
  current_message_tokens: number;
  reserved_output_tokens: number;
  total_estimated_tokens: number;
  selected_memory_items: SessionMemoryItemRecord[];
  selected_summary_id: string | null;
  selected_recent_count: number;
  excluded_reasons: Array<{ memory_item_id: string; reason: string }>;
  truncated: boolean;
}
