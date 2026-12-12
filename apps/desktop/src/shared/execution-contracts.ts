export type ExecutionRunState =
  | "queued"
  | "validating"
  | "running"
  | "paused-for-human"
  | "cancelling"
  | "cancelled"
  | "completed"
  | "failed"
  | "interrupted"
  | "rolled-back";

export type ExecutionStepState =
  | "pending"
  | "ready"
  | "running"
  | "retrying"
  | "falling-back"
  | "waiting-human"
  | "completed"
  | "failed"
  | "cancelled"
  | "skipped"
  | "rolled-back";

export type SupportedExecutionKind =
  | "local-model"
  | "external-provider"
  | "deterministic"
  | "human-checkpoint";

export interface StepExecutionBinding {
  plan_step_id: string;
  selection_decision_id: string;
  authorization_grant_id: string;
  execution_kind: SupportedExecutionKind;
  input_overrides?: Record<string, unknown>;
}

export interface StartExecutionRequest {
  plan_id: string;
  step_bindings: StepExecutionBinding[];
  requested_by?: string;
  dry_run?: boolean;
}

export interface ExecutionRunRecord {
  execution_run_id: string;
  plan_id: string;
  plan_revision: number;
  state: ExecutionRunState;
  total_steps: number;
  completed_steps: number;
  total_retries: number;
  max_retries_per_run: number;
  total_output_bytes: number;
  current_step_id: string | null;
  error_code: string | null;
  error_message: string | null;
  interrupted_reason: string | null;
  outcome_unknown_warning: boolean;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  updated_at: string;
}

export interface ExecutionRunStepRecord {
  execution_step_id: string;
  execution_run_id: string;
  plan_step_id: string;
  step_order: number;
  execution_kind: SupportedExecutionKind;
  agent_id: string;
  skill_id: string;
  selection_decision_id: string;
  authorization_grant_id: string;
  state: ExecutionStepState;
  result_state: string | null;
  current_target_kind: string | null;
  current_target_id: string | null;
  attempt_count: number;
  retry_count: number;
  fallback_count: number;
  active_output_id: string | null;
  error_code: string | null;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  updated_at: string;
}

export interface ExecutionAttemptRecord {
  attempt_id: string;
  execution_run_id: string;
  execution_step_id: string;
  attempt_number: number;
  target_kind: string;
  target_id: string;
  provider_id: string | null;
  model_id: string | null;
  status: string;
  failure_category: string | null;
  retryable: boolean;
  duration_ms: number;
  error_code: string | null;
  error_message: string | null;
  started_at: string;
  completed_at: string | null;
}

export interface ExecutionStepOutputRecord {
  output_id: string;
  execution_run_id: string;
  execution_step_id: string;
  plan_step_id: string;
  output_index: number;
  content_type: string;
  content_text: string;
  byte_size: number;
  content_sha256: string;
  is_active: boolean;
  superseded_by_output_id: string | null;
  rolled_back: boolean;
  created_at: string;
}

export interface ExecutionHumanCheckpointRecord {
  checkpoint_id: string;
  execution_run_id: string;
  execution_step_id: string;
  plan_step_id: string;
  status: "pending" | "approved" | "rejected" | "revision-requested";
  prompt_summary: string;
  decision_note: string | null;
  decided_by: string | null;
  created_at: string;
  decided_at: string | null;
}

export interface ExecutionDetailResponse {
  execution_run: ExecutionRunRecord;
  steps: ExecutionRunStepRecord[];
  human_checkpoints: ExecutionHumanCheckpointRecord[];
}
