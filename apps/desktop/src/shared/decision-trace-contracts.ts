export interface DecisionFactorRecord {
  factor_id: string;
  decision_trace_id: string;
  trace_id: string;
  factor_category: string;
  safe_description: string;
  result: string;
  weight: number;
  hard_constraint: boolean;
  evidence_confidence: string;
}

export interface DecisionTraceRecord {
  decision_trace_id: string;
  trace_id: string;
  decision_type: string;
  decision_entity_id: string;
  policy_versions_json: string;
  decision_result: string;
  safe_summary: string;
  human_action_required: boolean;
  superseded: boolean;
  expired: boolean;
  created_at: string;
  factors: DecisionFactorRecord[];
}
