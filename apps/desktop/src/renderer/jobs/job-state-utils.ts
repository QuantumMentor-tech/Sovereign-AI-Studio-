/**
 * Job state utilities for renderer display — Step 22.
 */
import type { JobState } from '../../shared/task-contracts.js';
import { TERMINAL_JOB_STATES } from '../../shared/task-contracts.js';

export function isTerminalState(state: JobState): boolean {
  return TERMINAL_JOB_STATES.has(state);
}

export function jobStateLabel(state: JobState): string {
  switch (state) {
    case 'queued':     return 'Queued';
    case 'running':    return 'Running';
    case 'cancelling': return 'Cancelling';
    case 'cancelled':  return 'Cancelled';
    case 'succeeded':  return 'Succeeded';
    case 'failed':     return 'Failed';
    case 'timed-out':  return 'Timed out';
  }
}

export function jobStateColor(state: JobState): string {
  switch (state) {
    case 'succeeded': return 'var(--sov-color-success-text)';
    case 'failed':
    case 'timed-out': return 'var(--sov-color-danger-text)';
    case 'running':   return 'var(--sov-color-accent-primary)';
    default:          return 'var(--sov-color-text-tertiary)';
  }
}
