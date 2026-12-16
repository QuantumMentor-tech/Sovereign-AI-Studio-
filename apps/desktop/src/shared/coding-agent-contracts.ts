export type CodingTaskType =
  | "explain"
  | "investigate"
  | "fix-bug"
  | "add-feature"
  | "refactor-bounded"
  | "add-tests"
  | "improve-accessibility"
  | "improve-performance-bounded"
  | "improve-security-bounded"
  | "update-documentation"
  | "prepare-migration"
  | "review-diff"
  | "review-architecture"
  | "review-ui-regression"
  | "prepare-release-notes";

export type CodingRiskCategory = "low" | "moderate" | "high" | "critical";

export type CodingTaskState =
  | "draft"
  | "awaiting-plan-approval"
  | "analyzing"
  | "proposing-changes"
  | "awaiting-change-approval"
  | "testing"
  | "reviewing"
  | "completed"
  | "completed-with-warnings"
  | "cancelled"
  | "failed"
  | "blocked";

export interface CodingAgentSettings {
  settings_id: string;
  enabled: boolean;
  prefer_local_models: boolean;
  allow_external_with_approval: boolean;
  max_files_to_modify: number;
  max_files_to_create: number;
  max_files_to_quarantine: number;
  max_total_diff_lines: number;
  max_execution_minutes: number;
  max_test_minutes: number;
  max_repair_cycles: number;
  require_independent_review_high: boolean;
  updated_at: string;
}

export interface CodingAgentStatus {
  agent_id: string;
  display_name: string;
  agent_version: string;
  agent_category: string;
  enabled: boolean;
  enabled_by_default: boolean;
  local_first: boolean;
  capabilities_count: number;
  excluded_capabilities_count: number;
  skills_count: number;
  policy_version: string;
}

export interface CodingTaskRecord {
  task_id: string;
  project_id: string;
  workspace_id: string;
  workspace_root_id: string;
  repository_id: string;
  task_type: CodingTaskType;
  risk_category: CodingRiskCategory;
  objective: string;
  state: CodingTaskState;
  baseline: Record<string, unknown>;
  instructions: string[];
  architecture: Record<string, unknown>;
  change_budget: Record<string, unknown>;
  active_plan_id?: string | null;
  active_change_set_id?: string | null;
  retry_count: number;
  warnings: string[];
  limitations: string[];
  rollback_note: string;
  created_at: string;
  updated_at: string;
}
