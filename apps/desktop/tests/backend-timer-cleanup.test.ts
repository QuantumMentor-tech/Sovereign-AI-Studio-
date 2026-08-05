/**
 * backend-timer-cleanup.test.ts — Step 21
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendHealthScheduler } from '../src/main/backend/backend-health-scheduler.js';

const TIMER_HANDLE = { unref: () => {} } as unknown as ReturnType<typeof setInterval>;
const TIMEOUT_HANDLE = { unref: () => {} } as unknown as ReturnType<typeof setTimeout>;

describe('Timer cleanup', () => {
  it('health scheduler clears interval on stop', () => {
    const clearInterval = vi.fn();
    const clearTimeout = vi.fn();
    const scheduler = new BackendHealthScheduler(
      { runCheck: async () => 'healthy', onResult: () => {} },
      {
        setInterval: vi.fn().mockReturnValue(TIMER_HANDLE),
        clearInterval,
        setTimeout: vi.fn().mockReturnValue(TIMEOUT_HANDLE),
        clearTimeout,
      }
    );
    scheduler.start(1);
    scheduler.stop();
    expect(clearInterval).toHaveBeenCalledWith(TIMER_HANDLE);
  });

  it('health scheduler clears resume timer on stop', () => {
    const clearTimeout = vi.fn();
    const scheduler = new BackendHealthScheduler(
      { runCheck: async () => 'healthy', onResult: () => {} },
      {
        setInterval: vi.fn().mockReturnValue(TIMER_HANDLE),
        clearInterval: vi.fn(),
        setTimeout: vi.fn().mockReturnValue(TIMEOUT_HANDLE),
        clearTimeout,
      }
    );
    scheduler.start(1);
    scheduler.pause();
    scheduler.resume(1); // sets resume timeout = TIMEOUT_HANDLE
    scheduler.stop();    // clears interval + resume timer
    expect(clearTimeout).toHaveBeenCalledWith(TIMEOUT_HANDLE);
  });

  it('no timers remain after final stop', () => {
    const clearInterval = vi.fn();
    const clearTimeout = vi.fn();
    const scheduler = new BackendHealthScheduler(
      { runCheck: async () => 'healthy', onResult: () => {} },
      {
        setInterval: vi.fn().mockReturnValue(TIMER_HANDLE),
        clearInterval,
        setTimeout: vi.fn().mockReturnValue(TIMEOUT_HANDLE),
        clearTimeout,
      }
    );
    scheduler.start(1);
    scheduler.stop();
    scheduler.stop(); // Idempotent
    expect(clearInterval).toHaveBeenCalledWith(TIMER_HANDLE);
  });

  it('stop is safe when no timer is active', () => {
    const clearInterval = vi.fn();
    const scheduler = new BackendHealthScheduler(
      { runCheck: async () => 'healthy', onResult: () => {} },
      {
        setInterval: vi.fn().mockReturnValue(TIMER_HANDLE),
        clearInterval,
        setTimeout: vi.fn().mockReturnValue(TIMEOUT_HANDLE),
        clearTimeout: vi.fn(),
      }
    );
    expect(() => scheduler.stop()).not.toThrow();
    expect(clearInterval).not.toHaveBeenCalled();
  });
});
