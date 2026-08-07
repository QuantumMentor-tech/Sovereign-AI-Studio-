/**
 * Step 23 task contracts — validates new states and constants.
 */
import { describe, it, expect } from 'vitest';
import {
  TERMINAL_JOB_STATES,
  ACTIVE_JOB_STATES,
  CANCELLABLE_JOB_STATES,
  isJobSnapshot,
  type JobState,
} from '../src/shared/task-contracts.js';

describe('Step 23 task contracts', () => {
  it('cancelling is an active state', () => {
    expect(ACTIVE_JOB_STATES.has('cancelling')).toBe(true);
  });

  it('cancelled is a terminal state', () => {
    expect(TERMINAL_JOB_STATES.has('cancelled')).toBe(true);
  });

  it('CANCELLABLE_JOB_STATES includes queued, running, cancelling', () => {
    expect(CANCELLABLE_JOB_STATES.has('queued')).toBe(true);
    expect(CANCELLABLE_JOB_STATES.has('running')).toBe(true);
    expect(CANCELLABLE_JOB_STATES.has('cancelling')).toBe(true);
  });

  it('succeeded is not cancellable', () => {
    expect(CANCELLABLE_JOB_STATES.has('succeeded')).toBe(false);
  });

  it('cancelled is not cancellable', () => {
    expect(CANCELLABLE_JOB_STATES.has('cancelled')).toBe(false);
  });

  it('terminal and active states are mutually exclusive', () => {
    for (const s of TERMINAL_JOB_STATES) {
      expect(ACTIVE_JOB_STATES.has(s as JobState)).toBe(false);
    }
  });

  it('all 7 states are covered by terminal or active', () => {
    const all: JobState[] = ['queued', 'running', 'cancelling', 'cancelled', 'succeeded', 'failed', 'timed-out'];
    for (const s of all) {
      expect(TERMINAL_JOB_STATES.has(s) || ACTIVE_JOB_STATES.has(s)).toBe(true);
    }
  });

  it('isJobSnapshot accepts a snapshot with progress', () => {
    const snap = {
      job_id: 'test-id',
      task_type: 'diagnostics.backend-self-check',
      task_version: '1.0',
      state: 'running' as JobState,
      revision: 2,
      created_at: new Date().toISOString(),
      started_at: new Date().toISOString(),
      completed_at: null,
      result: null,
      error: null,
      progress: {
        sequence: 1,
        stage: 'running-checks',
        message: 'Checking: Service readiness (1/5)',
        percentage: 20,
      },
    };
    expect(isJobSnapshot(snap)).toBe(true);
  });

  it('isJobSnapshot accepts a snapshot with cancelling state', () => {
    const snap = {
      job_id: 'test-id',
      task_type: 't',
      task_version: '1',
      state: 'cancelling' as JobState,
      revision: 3,
      created_at: new Date().toISOString(),
      started_at: null,
      completed_at: null,
      result: null,
      error: null,
    };
    expect(isJobSnapshot(snap)).toBe(true);
  });
});
