/**
 * backend-status-store.test.ts — Step 20
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendStatusStore } from '../src/main/backend/backend-status-store.js';

describe('BackendStatusStore', () => {
  it('starts in stopped state', () => {
    const store = new BackendStatusStore();
    expect(store.current.status).toBe('stopped');
  });

  it('transitions to starting', () => {
    const store = new BackendStatusStore();
    store.transition('starting');
    expect(store.current.status).toBe('starting');
  });

  it('emits status-changed event on valid transition', () => {
    const store = new BackendStatusStore();
    const listener = vi.fn();
    store.on('status-changed', listener);
    store.transition('starting');
    expect(listener).toHaveBeenCalledOnce();
  });

  it('suppresses duplicate unchanged status emissions', () => {
    const store = new BackendStatusStore();
    store.transition('starting');
    const listener = vi.fn();
    store.on('status-changed', listener);
    store.transition('starting'); // duplicate — should be suppressed
    expect(listener).not.toHaveBeenCalled();
  });

  it('updates timestamp on transition', () => {
    const store = new BackendStatusStore();
    const before = new Date().toISOString();
    store.transition('starting');
    const after = new Date().toISOString();
    expect(store.current.updatedAt >= before).toBe(true);
    expect(store.current.updatedAt <= after).toBe(true);
  });

  it('returned snapshot is frozen (immutable)', () => {
    const store = new BackendStatusStore();
    const snap = store.current;
    expect(Object.isFrozen(snap)).toBe(true);
  });

  it('does not contain host, port, PID, or token fields', () => {
    const store = new BackendStatusStore();
    store.transition('ready', { backendVersion: '0.1.0' });
    const snap = store.current as unknown as Record<string, unknown>;
    expect(snap['host']).toBeUndefined();
    expect(snap['port']).toBeUndefined();
    expect(snap['pid']).toBeUndefined();
    expect(snap['token']).toBeUndefined();
    expect(snap['auth_token']).toBeUndefined();
  });

  it('preserves capabilities when set', () => {
    const store = new BackendStatusStore();
    const caps = { database: 'not-configured', models: 'not-configured', providers: 'disabled', agents: 'not-configured', tools: 'not-configured', memory: 'not-configured' } as const;
    store.transition('ready', { capabilities: caps });
    expect(store.current.capabilities?.database).toBe('not-configured');
  });
});
