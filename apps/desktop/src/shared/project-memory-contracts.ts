export type ProjectMemoryScopeType = "project" | "workspace" | "repository";
export type ProjectMemoryStalenessState = "current" | "possibly-stale" | "stale" | "invalid-reference" | "unknown";
export type ProjectMemoryContextEligibility = "automatic" | "task-matched" | "manual-only" | "never";

export interface ProjectMemorySettings {
  project_id: string;
  enabled: boolean;
  automatic_context_use: boolean;
  project_budget_ratio: number;
  combined_budget_ratio: number;
  archived: boolean;
  revision: number;
  updated_at: string;
}

export interface ProjectMemoryItemRecord {
  project_memory_id: string;
  project_id: string;
  scope_type: ProjectMemoryScopeType;
  workspace_id: string | null;
  repository_id: string | null;
  category: string;
  title: string;
  safe_summary: string;
  structured_value: Record<string, unknown>;
  source_type: string;
  source_references: string[];
  priority: number;
  context_eligibility: ProjectMemoryContextEligibility;
  verification_state: string;
  confidence: string;
  staleness_state: ProjectMemoryStalenessState;
  status: string;
  revision: number;
  created_at: string;
  updated_at: string;
  expires_at: string | null;
  last_used_at: string | null;
}

export interface ProjectMemoryConflictRecord {
  conflict_id: string;
  project_id: string;
  memory_item_a_id: string;
  memory_item_b_id: string | null;
  user_memory_item_id: string | null;
  conflict_type: string;
  reason: string;
  resolution_state: string;
  winning_memory_id: string | null;
  resolution_note: string | null;
  created_at: string;
  resolved_at: string | null;
}

export interface ProjectMemoryUseRecord {
  project_memory_use_id: string;
  project_id: string;
  project_memory_id: string;
  task_request_id: string | null;
  session_id: string | null;
  agent_id: string | null;
  skill_id: string | null;
  selection_reason: string;
  staleness_state: ProjectMemoryStalenessState;
  token_estimate: number;
  included: boolean;
  excluded_reason: string | null;
  used_at: string;
}
