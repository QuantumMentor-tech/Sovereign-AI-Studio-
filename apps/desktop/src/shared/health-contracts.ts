/**
 * Health renderer-facing contracts — Step 24.
 * No paths, PID, port, host, token, or log content.
 */

export type HealthStatus = 'healthy' | 'degraded' | 'unhealthy' | 'unavailable' | 'not-configured';

export interface ComponentHealthSnapshot {
  readonly name: string;
  readonly status: HealthStatus;
  readonly message?: string | null;
}

export interface SafeHealthMetrics {
  readonly uptime_seconds?: number | null;
  readonly worker_count?: number | null;
  readonly active_workers?: number | null;
  readonly queued_jobs?: number | null;
  readonly running_jobs?: number | null;
  readonly queue_capacity?: number | null;
  readonly queue_utilization_pct?: number | null;
  readonly retained_jobs?: number | null;
  readonly event_history_count?: number | null;
  readonly event_history_capacity?: number | null;
  readonly active_event_subscribers?: number | null;
  readonly logging_emitter_status?: string | null;
}

/** Renderer-safe health snapshot. No paths, PID, port, host, or token. */
export interface HealthSnapshot {
  readonly revision: number;
  readonly overall_status: HealthStatus;
  readonly checked_at: string;
  readonly components: readonly ComponentHealthSnapshot[];
  readonly safe_metrics: SafeHealthMetrics;
  readonly last_error: string | null;
  readonly can_refresh: boolean;
}

export const INITIAL_HEALTH_SNAPSHOT: HealthSnapshot = {
  revision: 0,
  overall_status: 'unavailable',
  checked_at: '',
  components: [],
  safe_metrics: {},
  last_error: null,
  can_refresh: false,
};

export function isHealthSnapshot(value: unknown): value is HealthSnapshot {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v['revision'] === 'number' &&
    typeof v['overall_status'] === 'string'
  );
}
