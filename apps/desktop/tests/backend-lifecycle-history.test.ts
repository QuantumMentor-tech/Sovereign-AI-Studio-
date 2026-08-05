/**
 * backend-lifecycle-history.test.ts — Step 21
 */
import { describe, it, expect } from 'vitest';
import { BackendLifecycleHistory } from '../src/main/backend/backend-lifecycle-history.js';

describe('BackendLifecycleHistory', () => {
  it('starts empty', () => {
    const h = new BackendLifecycleHistory();
    expect(h.size).toBe(0);
  });

  it('records entries', () => {
    const h = new BackendLifecycleHistory();
    h.record({ event: 'start', state: 'starting', revision: 1, errorCode: null, operationName: 'start', autoRestartConsumed: false });
    expect(h.size).toBe(1);
  });

  it('snapshot returns immutable copy', () => {
    const h = new BackendLifecycleHistory();
    h.record({ event: 'start', state: 'starting', revision: 1, errorCode: null, operationName: null, autoRestartConsumed: false });
    const snap = h.snapshot();
    expect(Object.isFrozen(snap)).toBe(true);
  });

  it('clears all entries on clear()', () => {
    const h = new BackendLifecycleHistory();
    h.record({ event: 'start', state: 'starting', revision: 1, errorCode: null, operationName: null, autoRestartConsumed: false });
    h.clear();
    expect(h.size).toBe(0);
  });

  it('trims to maximum 50 entries', () => {
    const h = new BackendLifecycleHistory();
    for (let i = 0; i < 60; i++) {
      h.record({ event: `evt_${i}`, state: 'ready', revision: i, errorCode: null, operationName: null, autoRestartConsumed: false });
    }
    expect(h.size).toBe(50);
  });

  it('entries are chronological (ring buffer drops oldest)', () => {
    const h = new BackendLifecycleHistory();
    for (let i = 0; i < 55; i++) {
      h.record({ event: `evt_${i}`, state: 'ready', revision: i, errorCode: null, operationName: null, autoRestartConsumed: false });
    }
    const snap = h.snapshot();
    expect(snap[0]?.event).toBe('evt_5'); // First 5 should have been dropped
  });

  it('records contain relativeMs field', () => {
    const h = new BackendLifecycleHistory();
    h.record({ event: 'start', state: 'starting', revision: 1, errorCode: null, operationName: null, autoRestartConsumed: false });
    const snap = h.snapshot();
    expect(typeof snap[0]?.relativeMs).toBe('number');
    expect(snap[0]!.relativeMs).toBeGreaterThanOrEqual(0);
  });

  it('records do not contain token-like fields', () => {
    const h = new BackendLifecycleHistory();
    h.record({ event: 'start', state: 'starting', revision: 1, errorCode: null, operationName: null, autoRestartConsumed: false });
    const entry = h.snapshot()[0]!;
    expect('token' in entry).toBe(false);
    expect('host' in entry).toBe(false);
    expect('port' in entry).toBe(false);
    expect('pid' in entry).toBe(false);
  });
});
