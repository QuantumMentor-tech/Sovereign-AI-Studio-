export type RollbackScope = "full-run" | "from-step";

export interface RollbackRequest {
  execution_run_id: string;
  scope: RollbackScope;
  target_step_id?: string;
  reason?: string;
}

export interface ExecutionRollbackRecord {
  rollback_id: string;
  execution_run_id: string;
  scope: RollbackScope;
  target_step_id: string | null;
  reason: string;
  status: string;
  superseded_output_count: number;
  created_at: string;
  completed_at: string | null;
}
