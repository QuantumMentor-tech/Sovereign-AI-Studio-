export type EvaluationRunState =
  | 'created'
  | 'validating'
  | 'preparing-fixtures'
  | 'running'
  | 'scoring'
  | 'awaiting-human-review'
  | 'completed'
  | 'completed-with-warnings'
  | 'cancelling'
  | 'cancelled'
  | 'failed'
  | 'interrupted'
  | 'invalid';

export interface EvaluationRun {
  run_id: string;
  suite_id: string;
  state: EvaluationRunState;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  critical_findings_count: number;
  started_at: string;
  completed_at: string | null;
}

export interface StartRunInput {
  suite_id: string;
  include_holdout?: boolean;
}
