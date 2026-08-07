/**
 * Job event IPC protocol helpers — Step 23.
 */
import { isJobEventEnvelope } from './job-event-contracts.js';
import type { JobEventEnvelope } from './job-event-contracts.js';

export const JOB_EVENT_IPC_CHANNELS = {
  JOB_EVENT:  'jobs:event',
  JOB_CANCEL: 'jobs:cancel',
} as const;

/** Validate a job ID received over IPC. */
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
export function isValidJobIdForCancel(value: unknown): value is string {
  return typeof value === 'string' && UUID_RE.test(value);
}

/** Validate event payload from main process. */
export function validateJobEvent(raw: unknown): JobEventEnvelope | null {
  if (!isJobEventEnvelope(raw)) return null;
  // Additional safety: no sensitive fields
  const v = raw as unknown as Record<string, unknown>;
  if ('token' in v || 'password' in v || 'auth_token' in v) return null;
  return raw;
}
