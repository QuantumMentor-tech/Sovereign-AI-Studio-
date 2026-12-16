export interface CodingTestRunRecord {
  test_run_id: string;
  task_id: string;
  test_plan_id?: string | null;
  command_profile: string;
  sandbox_backend: string;
  test_type: string;
  state: string;
  duration_ms: number;
  passed_count: number;
  failed_count: number;
  skipped_count: number;
  pre_existing_failures: number;
  introduced_failures: number;
  output_truncated: boolean;
  cleanup_state: string;
  retry_count: number;
  summary: string;
  created_at: string;
}
