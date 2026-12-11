/**
 * Shared Execution Plan & Step contracts (Phase 8 Step 45).
 * No execution states (`running`, `completed`, `failed`, `cancelled`) exist.
 */

export type PlanState =
  | 'draft'
  | 'validating'
  | 'ready-for-review'
  | 'awaiting-approval'
  | 'approved'
  | 'rejected'
  | 'expired'
  | 'superseded'
  | 'invalid';

export type PlanStepState = 'proposed' | 'needs-review' | 'blocked' | 'approved' | 'removed';

export type StepKind =
  | 'analysis'
  | 'information-gathering'
  | 'content-generation'
  | 'content-editing'
  | 'code-generation'
  | 'code-review'
  | 'data-transformation'
  | 'decision'
  | 'human-review'
  | 'configuration'
  | 'validation'
  | 'future-tool-operation'
  | 'future-agent-operation';

export type RiskLevel = 'low' | 'moderate' | 'high' | 'critical' | 'unknown';
export type EstimatedEffort = 'small' | 'medium' | 'large' | 'unknown';
export type PlanningStrategy = 'deterministic-template' | 'local-model-assisted' | 'manual';

export interface PlanStepRecord {
  plan_step_id: string;
  plan_id: string;
  sequence_hint: number;
  title: string;
  description: string;
  step_kind: StepKind;
  required_capabilities: string[];
  preferred_route_type: string | null;
  preferred_target_id: string | null;
  dependencies: string[];
  risk_level: RiskLevel;
  requires_human_confirmation: boolean;
  requires_human_review: boolean;
  estimated_effort: EstimatedEffort;
  state: PlanStepState;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface PlanDependencyRecord {
  dependency_id: string;
  plan_id: string;
  predecessor_step_id: string;
  successor_step_id: string;
  created_at: string;
}

export interface PlanValidationFinding {
  validation_id: string;
  plan_id: string;
  category: string;
  result: 'valid' | 'valid-with-warnings' | 'invalid' | 'blocked';
  step_id: string | null;
  message: string;
  created_at: string;
}

export interface ExecutionPlanRecord {
  plan_id: string;
  task_request_id: string;
  routing_decision_id: string | null;
  plan_version: number;
  title: string;
  summary: string;
  state: PlanState;
  planning_strategy: PlanningStrategy;
  complexity: string;
  risk_level: RiskLevel;
  estimated_step_count: number;
  human_checkpoint_count: number;
  supersedes_plan_id: string | null;
  revision: number;
  created_at: string;
  updated_at: string;
  expires_at: string;
  steps: PlanStepRecord[];
  dependencies: PlanDependencyRecord[];
  validations: PlanValidationFinding[];
}

export interface PlanStepAddRequest {
  title: string;
  description?: string;
  step_kind?: StepKind;
  sequence_hint?: number;
  risk_level?: RiskLevel;
  requires_human_confirmation?: boolean;
  requires_human_review?: boolean;
}

export interface PlanStepUpdateRequest {
  title?: string;
  description?: string;
  sequence_hint?: number;
  preferred_route_type?: string;
  requires_human_confirmation?: boolean;
  requires_human_review?: boolean;
}

export interface PlanDependencyAddRequest {
  predecessor_step_id: string;
  successor_step_id: string;
}
