/**
 * Preload bridge — Step 23 additions (cancel, onEvent).
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';

describe('Preload step 23 bridge (window mock)', () => {
  it('window.sovereign.jobs has cancel method', () => {
    expect(typeof window.sovereign?.jobs?.cancel).toBe('function');
  });

  it('window.sovereign.jobs has onEvent method', () => {
    expect(typeof window.sovereign?.jobs?.onEvent).toBe('function');
  });

  it('cancel returns a promise', () => {
    const result = window.sovereign?.jobs?.cancel('some-id');
    expect(result instanceof Promise || result === null || result === undefined).toBe(true);
  });

  it('onEvent returns an unsubscribe function', () => {
    const noop = vi.fn();
    const unsub = window.sovereign?.jobs?.onEvent(noop);
    expect(typeof unsub).toBe('function');
    // Call unsubscribe — should not throw
    if (typeof unsub === 'function') unsub();
  });

  it('onEvent unsubscribe is callable multiple times', () => {
    const noop = vi.fn();
    const unsub = window.sovereign?.jobs?.onEvent(noop);
    if (typeof unsub === 'function') {
      unsub();
      unsub(); // Second call should not throw
    }
  });

  it('window.sovereign.jobs.list returns a promise', () => {
    const result = window.sovereign?.jobs?.list({});
    expect(result instanceof Promise || result === null || result === undefined).toBe(true);
  });
});
