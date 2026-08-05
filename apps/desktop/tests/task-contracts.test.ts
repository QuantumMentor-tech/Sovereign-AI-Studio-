/**
 * task-contracts.test.ts — Step 22
 */
import { describe, it, expect } from 'vitest';
import { TERMINAL_JOB_STATES, isJobSnapshot } from '../src/shared/task-contracts.js';

describe('Task contracts', () => {
  it('TERMINAL_JOB_STATES contains succeeded, failed, timed-out', () => {
    expect(TERMINAL_JOB_STATES.has('succeeded')).toBe(true);
    expect(TERMINAL_JOB_STATES.has('failed')).toBe(true);
    expect(TERMINAL_JOB_STATES.has('timed-out')).toBe(true);
    expect(TERMINAL_JOB_STATES.has('queued')).toBe(false);
    expect(TERMINAL_JOB_STATES.has('running')).toBe(false);
  });

  it('isJobSnapshot validates shape', () => {
    const valid = { job_id: 'abc', state: 'queued', revision: 1, task_type: 'x', task_version: '1.0', created_at: '', started_at: null, completed_at: null, result: null, error: null };
    expect(isJobSnapshot(valid)).toBe(true);
    expect(isJobSnapshot(null)).toBe(false);
    expect(isJobSnapshot({})).toBe(false);
    expect(isJobSnapshot({ job_id: 1, state: 'queued', revision: 1 })).toBe(false);
  });
});
