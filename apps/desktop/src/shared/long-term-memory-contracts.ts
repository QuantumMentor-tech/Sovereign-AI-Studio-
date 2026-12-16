export type LongTermMemoryCategory =
  | "user-preference"
  | "communication-preference"
  | "workflow-preference"
  | "stable-goal"
  | "reusable-constraint"
  | "tool-preference"
  | "model-preference"
  | "provider-preference"
  | "accessibility-preference"
  | "output-format-preference"
  | "personal-note";

export type LongTermMemoryScope = "global" | "domain" | "agent" | "tool-category";
export type LongTermMemorySourceType = "manual" | "session-promotion" | "user-confirmed-suggestion" | "import";
export type LongTermMemoryConfidence = "low" | "medium" | "high";
export type LongTermMemorySensitivity = "public" | "internal" | "personal" | "confidential" | "restricted";
export type LongTermMemoryContextEligibility = "automatic" | "manual-only" | "never";
export type LongTermMemoryExpirationPolicy = "never" | "30-days" | "90-days" | "180-days" | "1-year" | "custom";
export type LongTermMemoryStatus = "active" | "archived" | "deleted" | "expired" | "superseded";

export interface LongTermMemorySettings {
  user_profile_id: string;
  enabled: boolean;
  automatic_context_use: boolean;
  suggestion_enabled: boolean;
  default_budget_ratio: number;
  max_budget_ratio: number;
  default_expiration: LongTermMemoryExpirationPolicy;
  revision: number;
  updated_at: string;
}

export interface LongTermMemoryItemRecord {
  long_term_memory_id: string;
  user_profile_id: string;
  category: LongTermMemoryCategory;
  scope: LongTermMemoryScope;
  scope_target: string | null;
  title: string;
  statement: string;
  structured_value: Record<string, unknown>;
  source_type: LongTermMemorySourceType;
  confidence: LongTermMemoryConfidence;
  verification_state: string;
  sensitivity_category: LongTermMemorySensitivity;
  context_eligibility: LongTermMemoryContextEligibility;
  priority: number;
  status: LongTermMemoryStatus;
  revision: number;
  expiration_policy: LongTermMemoryExpirationPolicy;
  created_at: string;
  updated_at: string;
  last_used_at: string | null;
  expires_at: string | null;
}

export interface LongTermMemoryRevisionRecord {
  revision_id: string;
  long_term_memory_id: string;
  revision: number;
  title: string;
  statement: string;
  structured_value: Record<string, unknown>;
  scope: LongTermMemoryScope;
  scope_target: string | null;
  confidence: LongTermMemoryConfidence;
  verification_state: string;
  sensitivity_category: LongTermMemorySensitivity;
  context_eligibility: LongTermMemoryContextEligibility;
  priority: number;
  status: LongTermMemoryStatus;
  expiration_policy: LongTermMemoryExpirationPolicy;
  expires_at: string | null;
  change_reason: string;
  created_at: string;
}

export interface LongTermMemoryConflictRecord {
  conflict_id: string;
  user_profile_id: string;
  memory_item_a_id: string;
  memory_item_b_id: string;
  conflict_type: string;
  reason: string;
  resolution_state: string;
  winning_memory_id: string | null;
  resolution_note: string | null;
  created_at: string;
  resolved_at: string | null;
}
