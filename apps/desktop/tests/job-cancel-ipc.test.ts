/**
 * Job cancel IPC channels and protocol — Step 23 desktop test.
 */
import { describe, it, expect } from 'vitest';
import { TaskIpcChannels } from '../src/shared/task-ipc-channels.js';
import { isValidJobIdForCancel, validateJobEvent } from '../src/shared/job-event-protocol.js';

describe('TaskIpcChannels step 23', () => {
  it('has CANCEL_JOB channel', () => {
    expect(TaskIpcChannels.CANCEL_JOB).toBe('jobs:cancel');
  });

  it('has JOB_EVENT channel', () => {
    expect(TaskIpcChannels.JOB_EVENT).toBe('jobs:event');
  });

  it('has exactly 6 channels', () => {
    const keys = Object.keys(TaskIpcChannels);
    expect(keys).toHaveLength(6);
  });

  it('channel values are all unique', () => {
    const values = Object.values(TaskIpcChannels);
    expect(new Set(values).size).toBe(values.length);
  });
});

describe('isValidJobIdForCancel', () => {
  it('accepts a valid UUID v4', () => {
    expect(isValidJobIdForCancel('550e8400-e29b-41d4-a716-446655440000')).toBe(true);
  });

  it('rejects non-string', () => {
    expect(isValidJobIdForCancel(null)).toBe(false);
    expect(isValidJobIdForCancel(123)).toBe(false);
  });

  it('rejects non-UUID string', () => {
    expect(isValidJobIdForCancel('not-a-uuid')).toBe(false);
    expect(isValidJobIdForCancel('')).toBe(false);
  });

  it('rejects path traversal attempt', () => {
    expect(isValidJobIdForCancel('../etc/passwd')).toBe(false);
  });
});

describe('validateJobEvent', () => {
  const valid = {
    event_id: 1,
    event_type: 'job.created',
    backend_session_id: 'sess-1',
    job_id: null,
    job_revision: null,
    occurred_at: new Date().toISOString(),
    payload: {},
  };

  it('accepts a valid envelope', () => {
    expect(validateJobEvent(valid)).not.toBeNull();
  });

  it('rejects envelope with token field', () => {
    expect(validateJobEvent({ ...valid, token: 'secret' })).toBeNull();
  });

  it('rejects envelope with password field', () => {
    expect(validateJobEvent({ ...valid, password: 'pass' })).toBeNull();
  });

  it('rejects null', () => {
    expect(validateJobEvent(null)).toBeNull();
  });

  it('rejects non-object', () => {
    expect(validateJobEvent('string')).toBeNull();
  });
});
