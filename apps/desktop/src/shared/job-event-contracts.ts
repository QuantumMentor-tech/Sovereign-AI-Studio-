/**
 * Job event contracts — Step 23.
 * Renderer-facing types for SSE events, progress, and cancellation.
 */

export type JobEventType =
  | 'job.created'
  | 'job.state.changed'
  | 'job.progress'
  | 'job.completed'
  | 'job.failed'
  | 'job.cancelled'
  | 'stream.reset';

export const ALL_JOB_EVENT_TYPES = new Set<JobEventType>([
  'job.created', 'job.state.changed', 'job.progress',
  'job.completed', 'job.failed', 'job.cancelled', 'stream.reset',
]);

export interface JobProgressSnapshot {
  readonly sequence: number;
  readonly stage: string;
  readonly message: string;
  readonly completed_units?: number;
  readonly total_units?: number;
  readonly percentage?: number;
}

export interface JobEventEnvelope {
  readonly event_id: number;
  readonly event_type: JobEventType;
  readonly backend_session_id: string;
  readonly job_id: string | null;
  readonly job_revision: number | null;
  readonly occurred_at: string;
  readonly payload: Record<string, unknown>;
}

export interface CancellationResult {
  readonly success: boolean;
  readonly jobId: string;
  readonly state: string;
  readonly safeMessage: string;
}

export type EventStreamStatus = 'connecting' | 'connected' | 'degraded' | 'disconnected';

/** Validate that a value looks like a job event envelope. */
export function isJobEventEnvelope(value: unknown): value is JobEventEnvelope {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v['event_id'] === 'number' &&
    typeof v['event_type'] === 'string' &&
    ALL_JOB_EVENT_TYPES.has(v['event_type'] as JobEventType) &&
    typeof v['backend_session_id'] === 'string'
  );
}
