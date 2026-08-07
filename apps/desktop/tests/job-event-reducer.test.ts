/**
 * jobStoreReducer — Step 23 desktop test.
 */
import { describe, it, expect } from 'vitest';
import { jobStoreReducer, type JobStoreState } from '../src/renderer/jobs/job-event-reducer.js';
import type { JobSnapshot } from '../src/shared/task-contracts.js';
import type { JobEventEnvelope } from '../src/shared/job-event-contracts.js';

const INITIAL_STATE: JobStoreState = { jobs: new Map(), sessionId: null };

function makeSnap(overrides: Partial<JobSnapshot> = {}): JobSnapshot {
  return {
    job_id: 'job-1',
    task_type: 'diagnostics.backend-self-check',
    task_version: '1.0',
    state: 'queued',
    revision: 1,
    created_at: new Date().toISOString(),
    started_at: null,
    completed_at: null,
    result: null,
    error: null,
    ...overrides,
  };
}

function makeEvent(overrides: Partial<JobEventEnvelope> = {}): JobEventEnvelope {
  return {
    event_id: 1,
    event_type: 'job.created',
    backend_session_id: 'sess-1',
    job_id: 'job-1',
    job_revision: 1,
    occurred_at: new Date().toISOString(),
    payload: {},
    ...overrides,
  };
}

describe('jobStoreReducer', () => {
  it('STREAM_RESET clears all jobs', () => {
    const state: JobStoreState = {
      jobs: new Map([['job-1', makeSnap()]]),
      sessionId: 'sess-1',
    };
    const next = jobStoreReducer(state, { type: 'STREAM_RESET' });
    expect(next.jobs.size).toBe(0);
    expect(next.sessionId).toBeNull();
  });

  it('APPLY_LIST sets jobs', () => {
    const snap = makeSnap();
    const next = jobStoreReducer(INITIAL_STATE, { type: 'APPLY_LIST', snapshots: [snap] });
    expect(next.jobs.has('job-1')).toBe(true);
  });

  it('APPLY_LIST rejects stale revisions', () => {
    const existing = makeSnap({ revision: 5 });
    const state: JobStoreState = {
      jobs: new Map([['job-1', existing]]),
      sessionId: null,
    };
    const stale = makeSnap({ revision: 3 });
    const next = jobStoreReducer(state, { type: 'APPLY_LIST', snapshots: [stale] });
    expect(next.jobs.get('job-1')?.revision).toBe(5);
  });

  it('APPLY_SNAPSHOT updates with higher revision', () => {
    const existing = makeSnap({ revision: 1 });
    const state: JobStoreState = {
      jobs: new Map([['job-1', existing]]),
      sessionId: null,
    };
    const updated = makeSnap({ revision: 2, state: 'running' });
    const next = jobStoreReducer(state, { type: 'APPLY_SNAPSHOT', snapshot: updated });
    expect(next.jobs.get('job-1')?.state).toBe('running');
  });

  it('APPLY_SNAPSHOT rejects stale snapshot', () => {
    const existing = makeSnap({ revision: 5 });
    const state: JobStoreState = {
      jobs: new Map([['job-1', existing]]),
      sessionId: null,
    };
    const stale = makeSnap({ revision: 2, state: 'queued' });
    const next = jobStoreReducer(state, { type: 'APPLY_SNAPSHOT', snapshot: stale });
    expect(next.jobs.get('job-1')?.revision).toBe(5);
  });

  it('APPLY_EVENT with job.progress updates progress on existing job', () => {
    const existing = makeSnap({ state: 'running' });
    const state: JobStoreState = {
      jobs: new Map([['job-1', existing]]),
      sessionId: 'sess-1',
    };
    const evt = makeEvent({
      event_type: 'job.progress',
      payload: { sequence: 1, stage: 'running-checks', message: 'Step 1', percentage: 20 },
    });
    const next = jobStoreReducer(state, { type: 'APPLY_EVENT', event: evt });
    const job = next.jobs.get('job-1');
    expect(job?.progress?.stage).toBe('running-checks');
    expect(job?.progress?.percentage).toBe(20);
  });

  it('APPLY_EVENT clears on session change', () => {
    const state: JobStoreState = {
      jobs: new Map([['job-1', makeSnap()]]),
      sessionId: 'sess-old',
    };
    const evt = makeEvent({ backend_session_id: 'sess-new' });
    const next = jobStoreReducer(state, { type: 'APPLY_EVENT', event: evt });
    expect(next.sessionId).toBe('sess-new');
    expect(next.jobs.size).toBe(0);
  });
});
