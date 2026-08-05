/**
 * backend-health-scheduler.test.ts — Step 21
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendHealthScheduler } from '../src/main/backend/backend-health-scheduler.js';

// Non-null timer handle for mock returns
const TIMER_HANDLE = { unref: () => {} } as unknown as ReturnType<typeof setInterval>;
const TIMEOUT_HANDLE = { unref: () => {} } as unknown as ReturnType<typeof setTimeout>;

function makeScheduler(overrides: {
  runCheck?: (gen: number) => Promise<'healthy' | 'unhealthy'>;
  onResult?: (gen: number, result: 'healthy' | 'unhealthy', failures: number) => void;
  setIntervalImpl?: () => ReturnType<typeof setInterval>;
  setTimeoutImpl?: () => ReturnType<typeof setTimeout>;
} = {}) {
  const clearInterval = vi.fn();
  const clearTimeout = vi.fn();
  const setInterval = vi.fn().mockImplementation(overrides.setIntervalImpl ?? (() => TIMER_HANDLE));
  const setTimeout = vi.fn().mockImplementation(overrides.setTimeoutImpl ?? (() => TIMEOUT_HANDLE));

  const scheduler = new BackendHealthScheduler(
    {
      runCheck: overrides.runCheck ?? (async () => 'healthy'),
      onResult: overrides.onResult ?? (() => {}),
    },
    { setInterval, clearInterval, setTimeout, clearTimeout }
  );

  return { scheduler, setInterval, clearInterval, setTimeout, clearTimeout };
}

describe('BackendHealthScheduler', () => {
  it('starts in stopped state', () => {
    const { scheduler } = makeScheduler();
    expect(scheduler.isRunning).toBe(false);
  });

  it('start registers interval timer', () => {
    const { scheduler, setInterval } = makeScheduler();
    scheduler.start(1);
    expect(setInterval).toHaveBeenCalledOnce();
  });

  it('stop clears interval timer', () => {
    const { scheduler, clearInterval } = makeScheduler();
    scheduler.start(1);
    scheduler.stop();
    expect(clearInterval).toHaveBeenCalledWith(TIMER_HANDLE);
    expect(scheduler.isRunning).toBe(false);
  });

  it('pause stops interval without marking scheduler stopped', () => {
    const { scheduler, clearInterval } = makeScheduler();
    scheduler.start(1);
    scheduler.pause();
    expect(clearInterval).toHaveBeenCalledWith(TIMER_HANDLE);
    expect(scheduler.isRunning).toBe(true);
  });

  it('resume after pause triggers immediate check via setTimeout', () => {
    const { scheduler, setTimeout } = makeScheduler();
    scheduler.start(1);
    scheduler.pause();
    scheduler.resume(1);
    expect(setTimeout).toHaveBeenCalled();
  });

  it('stale generation resume is ignored', () => {
    const { scheduler, setTimeout } = makeScheduler();
    scheduler.start(1);
    scheduler.pause();
    scheduler.resume(99); // wrong generation
    expect(setTimeout).not.toHaveBeenCalled();
  });

  it('consecutive failures counter starts at zero', () => {
    const { scheduler } = makeScheduler();
    expect(scheduler.consecutiveFailures).toBe(0);
  });

  it('resetFailures resets counter', () => {
    const { scheduler } = makeScheduler();
    scheduler.start(1);
    scheduler.resetFailures();
    expect(scheduler.consecutiveFailures).toBe(0);
  });

  it('start twice replaces old timer (no duplicate intervals)', () => {
    const { scheduler, setInterval, clearInterval } = makeScheduler();
    scheduler.start(1);
    scheduler.start(2); // Second start calls stop() first, clearing existing timer
    expect(clearInterval).toHaveBeenCalledWith(TIMER_HANDLE);
    expect(setInterval).toHaveBeenCalledTimes(2);
  });
});
