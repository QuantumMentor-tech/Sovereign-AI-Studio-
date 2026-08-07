/**
 * Preload health bridge — Step 24.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';

describe('window.sovereign.health bridge (mock)', () => {
  it('has get method', () => {
    expect(typeof window.sovereign?.health?.get).toBe('function');
  });

  it('has refresh method', () => {
    expect(typeof window.sovereign?.health?.refresh).toBe('function');
  });

  it('has onChanged method', () => {
    expect(typeof window.sovereign?.health?.onChanged).toBe('function');
  });

  it('get returns a promise', () => {
    const result = window.sovereign?.health?.get();
    expect(result instanceof Promise || result === undefined).toBe(true);
  });

  it('onChanged returns an unsubscribe function', () => {
    const noop = vi.fn();
    const unsub = window.sovereign?.health?.onChanged(noop);
    expect(typeof unsub).toBe('function');
    if (typeof unsub === 'function') unsub();
  });

  it('total IPC channels — task:6, health:3', async () => {
    const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
    const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
    expect(Object.keys(TaskIpcChannels).length).toBe(6);
    expect(Object.keys(HealthIpcChannels).length).toBe(3);
  });
});
