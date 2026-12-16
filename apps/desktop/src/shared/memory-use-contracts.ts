import type { LongTermMemoryItemRecord } from "./long-term-memory-contracts.js";

export interface LongTermMemoryUseRecord {
  use_record_id: string;
  user_profile_id: string;
  session_id: string;
  execution_id: string | null;
  long_term_memory_id: string;
  memory_revision: number;
  selection_reason: string;
  estimated_tokens: number;
  included: boolean;
  excluded_reason: string | null;
  created_at: string;
}

export interface LongTermMemorySelectionResult {
  budget_tokens: number;
  budget_ratio: number;
  tokens_used: number;
  selected: Array<LongTermMemoryItemRecord & { estimated_tokens: number; selection_reason: string }>;
  excluded: Array<{ long_term_memory_id: string; reason: string; estimated_tokens: number }>;
}
