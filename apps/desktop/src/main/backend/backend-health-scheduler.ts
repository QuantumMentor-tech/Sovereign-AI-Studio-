/**
 * Health check scheduler — Step 21.
 * Non-overlapping health checks tagged with current generation.
 * Pauses during suspend, resumes with immediate revalidation.
 * Reports to lifecycle manager via callbacks.
 */
import type { Generation } from './backend-generation.js';

export const HEALTH_INTERVAL_MS = 10_000;
export const MAX_CONSECUTIVE_FAILURES = 3;

export type HealthCheckResult = 'healthy' | 'unhealthy';

export interface HealthSchedulerCallbacks {
  /** Run the actual health check. Returns 'healthy' or 'unhealthy'. */
  runCheck: (gen: Generation) => Promise<HealthCheckResult>;
  /** Called when the check result arrives with the generation it belongs to. */
  onResult: (gen: Generation, result: HealthCheckResult, consecutiveFailures: number) => void;
}

type TimerHandle = ReturnType<typeof globalThis.setTimeout>;
type SetTimer = (callback: (...args: any[]) => void, delay?: number, ...args: any[]) => TimerHandle;
type ClearTimer = (handle: TimerHandle) => void;

export interface HealthSchedulerDeps {
  setInterval?: SetTimer;
  clearInterval?: ClearTimer;
  setTimeout?: SetTimer;
  clearTimeout?: ClearTimer;
}

export class BackendHealthScheduler {
  private _timer: ReturnType<typeof setInterval> | null = null;
  private _resumeTimer: ReturnType<typeof setTimeout> | null = null;
  private _running = false;
  private _suspended = false;
  private _currentCheckInFlight = false;
  private _consecutiveFailures = 0;
  private _generation: Generation = 0;
  private readonly _callbacks: HealthSchedulerCallbacks;
  private readonly _deps: Required<HealthSchedulerDeps>;

  constructor(callbacks: HealthSchedulerCallbacks, deps: HealthSchedulerDeps = {}) {
    this._callbacks = callbacks;
    this._deps = {
      setInterval:  deps.setInterval  ?? globalThis.setInterval.bind(globalThis),
      clearInterval: deps.clearInterval ?? globalThis.clearInterval.bind(globalThis),
      setTimeout:   deps.setTimeout   ?? globalThis.setTimeout.bind(globalThis),
      clearTimeout: deps.clearTimeout ?? globalThis.clearTimeout.bind(globalThis),
    };
  }

  /** Start health scheduling for the given generation. */
  start(generation: Generation): void {
    this.stop(); // Always stop before starting
    this._generation = generation;
    this._consecutiveFailures = 0;
    this._running = true;
    this._suspended = false;

    const timer = this._deps.setInterval(async () => {
      await this._tick();
    }, HEALTH_INTERVAL_MS);

    if (timer && typeof (timer as NodeJS.Timeout).unref === 'function') {
      (timer as NodeJS.Timeout).unref();
    }
    this._timer = timer;
  }

  /** Stop health scheduling and clear all timers. */
  stop(): void {
    this._running = false;
    this._clearTimer();
    this._clearResumeTimer();
  }

  /** Pause health checks during system suspend. */
  pause(): void {
    if (!this._running) return;
    this._suspended = true;
    this._clearTimer();
  }

  /**
   * Resume health checks after system resume.
   * Performs an immediate revalidation check before restarting the normal interval.
   */
  resume(generation: Generation): void {
    if (!this._running) return;
    if (generation !== this._generation) return; // Stale resume

    this._suspended = false;
    this._clearResumeTimer();

    // Immediate revalidation
    const rTimer = this._deps.setTimeout(async () => {
      if (!this._running || this._suspended) return;
      await this._tick();
      // Restart normal interval after immediate check
      if (this._running && !this._suspended) {
        this.start(this._generation);
      }
    }, 0);

    if (rTimer && typeof (rTimer as NodeJS.Timeout).unref === 'function') {
      (rTimer as NodeJS.Timeout).unref();
    }
    this._resumeTimer = rTimer;
  }

  /** Reset consecutive failure count after a successful restart. */
  resetFailures(): void {
    this._consecutiveFailures = 0;
  }

  get consecutiveFailures(): number {
    return this._consecutiveFailures;
  }

  get isRunning(): boolean {
    return this._running;
  }

  private async _tick(): Promise<void> {
    if (!this._running || this._suspended) return;
    if (this._currentCheckInFlight) return; // No overlap

    this._currentCheckInFlight = true;
    const gen = this._generation;

    try {
      const result = await this._callbacks.runCheck(gen);
      if (!this._running || gen !== this._generation) return; // Stale

      if (result === 'healthy') {
        this._consecutiveFailures = 0;
      } else {
        this._consecutiveFailures += 1;
      }

      this._callbacks.onResult(gen, result, this._consecutiveFailures);
    } catch {
      if (!this._running || gen !== this._generation) return;
      this._consecutiveFailures += 1;
      this._callbacks.onResult(gen, 'unhealthy', this._consecutiveFailures);
    } finally {
      this._currentCheckInFlight = false;
    }
  }

  private _clearTimer(): void {
    if (this._timer !== null) {
      this._deps.clearInterval(this._timer);
      this._timer = null;
    }
  }

  private _clearResumeTimer(): void {
    if (this._resumeTimer !== null) {
      this._deps.clearTimeout(this._resumeTimer);
      this._resumeTimer = null;
    }
  }
}
