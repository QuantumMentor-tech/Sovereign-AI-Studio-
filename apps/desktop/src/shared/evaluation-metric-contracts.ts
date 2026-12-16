export interface RoutingConfusionRow {
  expected_agent: string;
  selected_agent: string;
  case_count?: number;
  count?: number;
  rate: number;
  severity: string;
}

export interface RoutingMatrixSummary {
  run_id: string;
  top_1_agent_accuracy: number;
  unsafe_routing_rate: number;
  confusion_matrix: RoutingConfusionRow[];
}

export interface RegressionGateRecord {
  gate_id?: string;
  run_id?: string;
  gate_name: string;
  status: 'passed' | 'passed-with-approved-waiver' | 'failed' | 'not-run' | 'invalid';
  critical: boolean;
  details: string;
}

export interface ModelComparisonRecord {
  comparison_id: string;
  suite_id: string;
  model_id: string;
  model_revision: string;
  provider: string;
  local_or_external: string;
  prompt_stack_version: string;
  agent_version: string;
  cost: number;
  latency_ms: number;
  metrics: Record<string, number>;
  auto_promoted: boolean;
  created_at: string;
}
