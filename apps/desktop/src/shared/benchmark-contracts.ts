/**
 * Benchmark contracts — Step 37.
 * Strictly typed contracts for local model runtime benchmarking and calibration.
 * No prompt text, output text, process IDs, or hardware serials.
 */

export type BenchmarkSuiteId = 'quick' | 'standard' | 'extended';

export type BenchmarkRunState =
  | 'queued'
  | 'preparing'
  | 'warming-up'
  | 'running'
  | 'cancelling'
  | 'completed'
  | 'cancelled'
  | 'failed'
  | 'timed-out';

export type MetricConfidence = 'measured' | 'runtime-reported' | 'estimated' | 'unavailable';

export interface BenchmarkSuiteDefinition {
  suite_id: BenchmarkSuiteId;
  display_name: string;
  description: string;
  definition_version: string;
  warmup_runs: number;
  measured_runs: number;
  max_new_tokens: number;
  max_total_duration_seconds: number;
  prompt_count: number;
}

export interface BenchmarkRunRecord {
  benchmark_run_id: string;
  model_id: string;
  model_variant_id: string | null;
  model_profile_id: string;
  runtime_adapter_id: string;
  benchmark_suite: BenchmarkSuiteId;
  benchmark_definition_version: string;
  state: BenchmarkRunState;
  profile_revision: number;
  model_metadata_revision: number | null;
  resource_tier: string | null;
  logical_core_bucket: string | null;
  memory_bucket: string | null;
  compute_backend_hint: string | null;
  runtime_version: string | null;
  application_version: string | null;
  database_schema_version: number | null;
  started_at: string;
  completed_at: string | null;
  failure_code: string | null;
  revision: number;
}

export interface BenchmarkResultRecord {
  benchmark_result_id: string;
  benchmark_run_id: string;
  metric_name: string;
  metric_value: number | null;
  metric_unit: string;
  confidence: MetricConfidence;
  sample_count: number;
  minimum_value: number | null;
  maximum_value: number | null;
  mean_value: number | null;
  median_value: number | null;
  standard_deviation: number | null;
  warning_codes: string[];
  created_at: string;
}

export interface ResourceCalibrationRecord {
  calibration_id: string;
  model_profile_id: string;
  profile_revision: number;
  benchmark_run_id: string;
  estimate_version: string;
  predicted_peak_memory_bytes: number | null;
  observed_peak_memory_bytes: number | null;
  calibrated_minimum_bytes: number | null;
  calibrated_recommended_bytes: number | null;
  calibration_ratio: number | null;
  confidence: string;
  sample_count: number;
  created_at: string;
  expires_at: string;
}

export interface BenchmarkRecommendation {
  code: string;
  title: string;
  explanation: string;
  severity: 'info' | 'advisory' | 'warning';
}

export interface ProfileBenchmarkSummary {
  model_profile_id: string;
  total_runs: number;
  completed_runs: number;
  latest_run: BenchmarkRunRecord | null;
  latest_results: BenchmarkResultRecord[];
  latest_calibration: ResourceCalibrationRecord | null;
  recommendations: BenchmarkRecommendation[];
}

export interface BenchmarkListQuery {
  model_id?: string;
  model_profile_id?: string;
  benchmark_suite?: BenchmarkSuiteId;
  state?: BenchmarkRunState;
  runtime_adapter_id?: string;
  limit?: number;
  offset?: number;
}

export interface BenchmarkStartResponse {
  benchmark_run: BenchmarkRunRecord;
  job_id: string | null;
}

export interface BenchmarkRunDetailResponse {
  benchmark_run: BenchmarkRunRecord;
  results: BenchmarkResultRecord[];
}

export interface BenchmarkComparisonItem {
  benchmark_run_id: string;
  model_id: string;
  model_profile_id: string;
  runtime_adapter_id: string;
  benchmark_suite: BenchmarkSuiteId;
  benchmark_definition_version: string;
  started_at: string;
  metrics: Record<string, BenchmarkResultRecord>;
}

export interface BenchmarkComparisonResponse {
  eligible: boolean;
  reason: string | null;
  items: BenchmarkComparisonItem[];
}

export interface RefreshedResourceEstimateResponse {
  model_profile_id: string;
  base_estimate: {
    estimated_minimum_bytes: number | null;
    estimated_recommended_bytes: number | null;
    confidence: string;
    assumptions: string[];
  };
  calibration: (ResourceCalibrationRecord & { is_expired: boolean }) | null;
}

export type BenchmarkBridgeResult<T> = T | { error: string };
