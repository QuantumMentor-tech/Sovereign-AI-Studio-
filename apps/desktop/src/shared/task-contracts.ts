/**
 * Task and job renderer-facing contracts — Step 22.
 * Readonly fields. Strict unions. No handler internals.
 */

export type JobState = 'queued' | 'running' | 'succeeded' | 'failed' | 'timed-out';

export const TERMINAL_JOB_STATES = new Set<JobState>(['succeeded', 'failed', 'timed-out']);

export interface TaskCatalogEntry {
  readonly task_type: string;
  readonly task_version: string;
  readonly display_name: string;
  readonly description: string;
  readonly timeout_seconds: number;
}

export interface TaskCatalogResponse {
  readonly tasks: readonly TaskCatalogEntry[];
}

export interface JobSafeError {
  readonly code: string;
  readonly message: string;
}

export interface JobSnapshot {
  readonly job_id: string;
  readonly task_type: string;
  readonly task_version: string;
  readonly state: JobState;
  readonly revision: number;
  readonly created_at: string;
  readonly started_at: string | null;
  readonly completed_at: string | null;
  readonly result: Record<string, unknown> | null;
  readonly error: JobSafeError | null;
}

export interface JobListQuery {
  readonly limit?: number;
  readonly state?: JobState | null;
}

export interface JobListResponse {
  readonly jobs: readonly JobSnapshot[];
  readonly count: number;
}

export interface JobSubmitRequest {
  readonly task_type: string;
  readonly task_version: string;
  readonly parameters: Record<string, unknown>;
}

export interface JobSubmitResult {
  readonly success: boolean;
  readonly job: JobSnapshot | null;
  readonly safeMessage: string;
}

/** Validate that a value looks like a valid JobSnapshot. */
export function isJobSnapshot(value: unknown): value is JobSnapshot {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v['job_id'] === 'string' &&
    typeof v['state'] === 'string' &&
    typeof v['revision'] === 'number'
  );
}
