/**
 * Shared Model Selection contracts (Phase 8 Step 47).
 * No execution methods, score weights, or arbitrary target IDs from renderer.
 */
import type { FallbackRouteRecord } from './fallback-routing-contracts.js';

export type ExecutionTargetKind =
  | 'local-model-profile'
  | 'external-provider-model'
  | 'deterministic-executor'
  | 'human-only'
  | 'unavailable';

export type SelectionConfidence = 'high' | 'medium' | 'low' | 'unknown';

export type SelectionDecisionState =
  | 'draft'
  | 'evaluating'
  | 'recommended'
  | 'awaiting-permission-review'
  | 'approved-for-gating'
  | 'rejected'
  | 'expired'
  | 'superseded'
  | 'invalid';

export interface ModelSelectionRequestRecord {
  selection_request_id: string;
  task_request_id: string;
  routing_decision_id: string | null;
  plan_id: string;
  plan_revision: number;
  plan_step_id: string;
  agent_id: string;
  agent_version: string;
  skill_id: string;
  skill_version: string;
  required_capabilities: string[];
  required_input_tokens: number;
  requested_output_tokens: number;
  required_output_kind: string;
  sensitivity_category: string;
  local_only: boolean;
  external_allowed: boolean;
  revision: number;
  created_at: string;
}

export interface SelectionCandidateRecord {
  candidate_id: string;
  selection_decision_id: string;
  execution_target_kind: ExecutionTargetKind;
  execution_target_id: string;
  runtime_or_provider_id: string | null;
  model_id: string | null;
  profile_id: string | null;
  eligible: boolean;
  score: number;
  capability_match: string;
  context_fit: string;
  resource_fit: string;
  provider_fit: string;
  privacy_fit: string;
  cost_fit: string;
  confidence: SelectionConfidence;
  blocking_reasons: string[];
  warning_codes: string[];
  score_breakdown: Record<string, number>;
  created_at: string;
  display_name?: string;
}

export interface ConfidenceEvidenceRecord {
  evidence_id: string;
  selection_decision_id: string;
  candidate_id: string | null;
  evidence_type: string;
  evidence_source: string;
  confidence: string;
  observed_value: string;
  safe_summary: string;
  observed_at: string;
  expires_at: string;
}

export interface ModelSelectionDecisionRecord {
  selection_decision_id: string;
  selection_request_id: string;
  scoring_policy_id: string;
  scoring_policy_version: string;
  primary_candidate_id: string | null;
  selection_confidence: SelectionConfidence;
  decision_state: SelectionDecisionState;
  safe_summary: string;
  warning_codes: string[];
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
  candidates: SelectionCandidateRecord[];
  evidence: ConfidenceEvidenceRecord[];
  fallback_route: FallbackRouteRecord | null;
}

export interface CreateSelectionRequestInput {
  agent_id: string;
  skill_id: string;
  required_input_tokens?: number;
  requested_output_tokens?: number;
}
