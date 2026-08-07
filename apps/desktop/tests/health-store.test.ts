/**
 * Health store — Step 24.
 */
import { describe, it, expect } from 'vitest';
import { HealthStore } from '../src/main/health/health-store.js';
import type { RawDeepHealth } from '../src/main/health/backend-health-client.js';

function makeRaw(status: string = 'healthy'): RawDeepHealth {
  return {
    overall_status: status as any,
    checked_at: new Date().toISOString(),
    backend_version: '0.1.0',
    components: [{ name: 'backend-service', status: status as any }],
    metrics: { worker_count: 2 },
  };
}

describe('HealthStore', () => {
  it('starts with unavailable snapshot', () => {
    const store = new HealthStore();
    expect(store.current.overall_status).toBe('unavailable');
  });

  it('apply updates current snapshot', () => {
    const store = new HealthStore();
    store.apply(makeRaw('healthy'));
    expect(store.current.overall_status).toBe('healthy');
  });

  it('revisions are monotonically increasing', () => {
    const store = new HealthStore();
    store.apply(makeRaw('healthy'));
    const r1 = store.current.revision;
    store.apply(makeRaw('degraded'));
    expect(store.current.revision).toBeGreaterThan(r1);
  });

  it('applyError marks unavailable with message', () => {
    const store = new HealthStore();
    store.applyError('Backend is down');
    expect(store.current.overall_status).toBe('unavailable');
    expect(store.current.last_error).toBe('Backend is down');
  });

  it('markUnavailable clears to unavailable', () => {
    const store = new HealthStore();
    store.apply(makeRaw('healthy'));
    store.markUnavailable();
    expect(store.current.overall_status).toBe('unavailable');
  });

  it('reset clears snapshot', () => {
    const store = new HealthStore();
    store.apply(makeRaw('healthy'));
    store.reset();
    expect(store.current.revision).toBe(0);
  });

  it('snapshot has no sensitive fields', () => {
    const store = new HealthStore();
    store.apply(makeRaw('healthy'));
    const json = JSON.stringify(store.current);
    for (const bad of ['token', 'port', 'pid', 'host', 'path', 'secret']) {
      expect(json).not.toContain(`"${bad}"`);
    }
  });
});
