export interface ExecutionRecoveryOptions {
  execution_run_id: string;
  state: string;
  can_resume: boolean;
  can_rollback: boolean;
  can_terminate: boolean;
  outcome_unknown_warning: boolean;
  interrupted_reason: string | null;
  latest_checkpoint_id: string | null;
  next_plan_step_id: string | null;
  pending_step_ids: string[];
}
