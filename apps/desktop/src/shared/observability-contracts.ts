export interface RetentionPolicyRecord {
  policy_id: string;
  task_history_days: number;
  security_audit_days: number;
  performance_metrics_days: number;
  completed_events_days: number;
  failed_events_days: number;
  updated_at: string;
}

export interface UpdateRetentionPolicyRequest {
  task_history_days: number;
  security_audit_days: number;
  performance_metrics_days: number;
  completed_events_days: number;
  failed_events_days: number;
}

export interface RetentionRunRecord {
  retention_run_id: string;
  status: string;
  deleted_trace_count: number;
  deleted_event_count: number;
  deleted_metric_count: number;
  preserved_active_count: number;
  started_at: string;
  completed_at: string | null;
}

export interface SecurityAuditEventRecord {
  audit_event_id: string;
  trace_id: string | null;
  action_kind: string;
  actor_kind: string;
  entity_kind: string;
  entity_id: string;
  outcome: string;
  safe_reason_code: string;
  occurred_at: string;
  recorded_at: string;
}

export interface PerformanceMetricSummary {
  count: number;
  minimum: number;
  maximum: number;
  mean: number;
  median: number;
  standard_deviation: number;
  unknown_count: number;
}

export interface PerformanceSummaryResponse {
  metrics: Record<string, PerformanceMetricSummary>;
  total_samples: number;
}

export interface DiagnosticExportRecord {
  export_id: string;
  format_version: string;
  file_extension: string;
  included_sections_json: string;
  manifest_sha256: string;
  record_count: number;
  created_at: string;
}

export interface DiagnosticExportRequest {
  limit?: number;
}
