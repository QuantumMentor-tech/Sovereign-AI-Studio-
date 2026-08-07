/**
 * Task and job renderer-facing contracts — Step 23 (updated from Step 22).
 * Readonly fields. Strict unions. No handler internals.
 * Added: cancelling, cancelled states; progress field; CANCELLABLE_JOB_STATES.
 */

export type JobState = 'queued' | 'running' | 'cancelling' | 'cancelled' | 'succeeded' | 'failed' | 'timed-out';

export const TERMINAL_JOB_STATES = new Set<JobState>(['succeeded', 'failed', 'timed-out', 'cancelled']);
export const ACTIVE_JOB_STATES = new Set<JobState>(['queued', 'running', 'cancelling']);
export const CANCELLABLE_JOB_STATES = new Set<JobState>(['queued', 'running', 'cancelling']);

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

export interface JobProgressSnapshot {
  readonly sequence: number;
  readonly stage: string;
  readonly message: string;
  readonly percentage?: number;
  readonly completed_units?: number;
  readonly total_units?: number;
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
  readonly progress?: JobProgressSnapshot | null;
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
