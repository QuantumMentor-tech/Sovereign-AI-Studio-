/**
 * Shared task routing decision & candidate contracts (Phase 8 Step 44).
 */

export type RouteType =
  | 'local-model'
  | 'external-provider'
  | 'human-clarification'
  | 'human-confirmation'
  | 'future-specialist-agent'
  | 'unsupported'
  | 'policy-blocked';

export type RoutingDecisionState =
  | 'draft'
  | 'recommended'
  | 'awaiting-confirmation'
  | 'approved'
  | 'rejected'
  | 'expired'
  | 'superseded';

export interface RoutingCandidateRecord {
  routing_candidate_id: string;
  routing_decision_id: string;
  route_type: RouteType;
  target_id: string | null;
  target_display_name: string;
  eligible: boolean;
  score: number | null;
  score_breakdown: Record<string, number>;
  capability_matches: string[];
  blocking_reasons: string[];
  warning_codes: string[];
  privacy_state: string;
  cost_state: string;
  availability_state: string;
  estimated_input_tokens: number;
  estimated_output_tokens: number;
  created_at: string;
}

export interface PolicyEvaluationRecord {
  policy_evaluation_id: string;
  routing_decision_id: string;
  policy_id: string;
  policy_version: string;
  result: 'passed' | 'warned' | 'blocked' | 'not-applicable';
  safe_reason_code: string | null;
  created_at: string;
}

export interface RoutingDecisionRecord {
  routing_decision_id: string;
  task_request_id: string;
  classification_id: string;
  router_version: string;
  recommended_route_type: RouteType;
  recommended_target_id: string | null;
  decision_state: RoutingDecisionState;
  summary: string;
  primary_reasons: string[];
  warning_codes: string[];
  human_action_required: boolean;
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
  candidates: RoutingCandidateRecord[];
  policy_evaluations: PolicyEvaluationRecord[];
}
