/**
 * IPC payload validation for job-related requests — Step 22.
 */
import { isValidJobId, isValidTaskType, isValidTaskVersion, clampLimit } from '../../shared/task-protocol.js';
import type { JobSubmitRequest, JobListQuery, JobState } from '../../shared/task-contracts.js';

const VALID_JOB_STATES = new Set<string>(['queued', 'running', 'succeeded', 'failed', 'timed-out']);

export interface ValidatedSubmitRequest {
  readonly task_type: string;
  readonly task_version: string;
  readonly parameters: Record<string, unknown>;
}

export function validateSubmitRequest(raw: unknown): ValidatedSubmitRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Invalid request');
  const r = raw as Record<string, unknown>;
  if (!isValidTaskType(r['task_type'])) throw new Error('Invalid task_type');
  if (!isValidTaskVersion(r['task_version'])) throw new Error('Invalid task_version');
  const params = r['parameters'];
  if (typeof params !== 'object' || params === null || Array.isArray(params)) {
    throw new Error('Invalid parameters');
  }
  return {
    task_type: r['task_type'] as string,
    task_version: r['task_version'] as string,
    parameters: params as Record<string, unknown>,
  };
}

export function validateJobId(raw: unknown): string {
  if (!isValidJobId(raw)) throw new Error('Invalid job_id');
  return raw;
}

export function validateListQuery(raw: unknown): JobListQuery {
  if (typeof raw !== 'object' || raw === null) return {};
  const r = raw as Record<string, unknown>;
  const limit = clampLimit(r['limit']);
  const state = r['state'];
  if (state !== undefined && state !== null && !VALID_JOB_STATES.has(state as string)) {
    throw new Error('Invalid state filter');
  }
  return { limit, state: (state as JobState | null | undefined) ?? null };
}
