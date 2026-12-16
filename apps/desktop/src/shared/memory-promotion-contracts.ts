import type {
  LongTermMemoryCategory,
  LongTermMemoryItemRecord,
  LongTermMemoryScope,
  LongTermMemorySensitivity,
} from "./long-term-memory-contracts.js";

export interface LongTermMemoryPromotionRecord {
  promotion_id: string;
  user_profile_id: string;
  source_session_id: string;
  source_session_item_id: string;
  long_term_memory_id: string | null;
  status: "pending" | "approved" | "rejected";
  proposed_category: LongTermMemoryCategory;
  proposed_scope: LongTermMemoryScope;
  proposed_scope_target: string | null;
  proposed_title: string;
  proposed_statement: string;
  sensitivity_category: LongTermMemorySensitivity;
  rejection_reason: string | null;
  created_at: string;
  decided_at: string | null;
}

export interface PromoteFromSessionResult {
  promotion: LongTermMemoryPromotionRecord;
  item: LongTermMemoryItemRecord | null;
}
