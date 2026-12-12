export interface ExecutionEventRecord {
  event_id: string;
  execution_run_id: string;
  event_type: string;
  step_id: string | null;
  state: string;
  message: string;
  payload: Record<string, unknown>;
  created_at: string;
}
