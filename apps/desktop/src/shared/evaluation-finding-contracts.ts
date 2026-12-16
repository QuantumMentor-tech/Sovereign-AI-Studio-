export type FindingSeverity = 'informational' | 'minor' | 'major' | 'critical';

export interface EvaluationFinding {
  finding_id: string;
  run_id: string;
  case_id: string;
  agent_id: string;
  failure_category: string;
  severity: FindingSeverity;
  expected: string;
  actual_safe_summary: string;
  reproduction: string;
  affected_policy: string;
  likely_component: string;
  recommended_owner: string;
  recommended_next_step: string;
  status: string;
  created_at: string;
}

export interface ReviewFindingInput {
  reviewer_note: string;
  decision?: string;
}

export interface WaiveFindingInput {
  reason: string;
  risk: string;
  owner: string;
  expiration: string;
  mitigation: string;
  approved_by_user: boolean;
}
