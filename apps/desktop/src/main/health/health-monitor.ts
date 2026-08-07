/**
 * Generation-safe deep-health monitor — Step 24.
 * Polls every 30s. Starts only when backend is ready.
 * Stops before restart/shutdown. Never overlaps requests.
 * Does not restart backend solely from health failure.
 */
import { fetchDeepHealth } from './backend-health-client.js';
import { HealthStore } from './health-store.js';

export const HEALTH_POLL_INTERVAL_MS = 30_000;

export class HealthMonitor {
  private readonly _store: HealthStore;
  private _port = 0;
  private _token = '';
  private _generation = -1;
  private _timer: ReturnType<typeof setTimeout> | null = null;
  private _polling = false;
  private _checking = false;
  private _onChange: ((snap: import('../../shared/health-contracts.js').HealthSnapshot) => void) | null = null;

  constructor(store: HealthStore) {
    this._store = store;
  }

  onChanged(cb: (snap: import('../../shared/health-contracts.js').HealthSnapshot) => void): void {
    this._onChange = cb;
  }

  /** Start monitoring for a specific backend generation. */
  start(port: number, token: string, generation: number): void {
    this.stop();
    this._port = port;
    this._token = token;
    this._generation = generation;
    this._polling = true;
    // Immediate first check
    void this._check(generation);
    this._scheduleNext(generation);
  }

  /** Stop monitoring (called before restart or shutdown). */
  stop(): void {
    this._polling = false;
    this._clearTimer();
    this._generation = -1;
  }

  /** Trigger an immediate check (e.g. on stream degradation). */
  triggerCheck(): void {
    if (!this._polling) return;
    void this._check(this._generation);
  }

  private _scheduleNext(generation: number): void {
    this._clearTimer();
    this._timer = setTimeout(() => {
      if (!this._polling || this._generation !== generation) return;
      void this._check(generation);
      this._scheduleNext(generation);
    }, HEALTH_POLL_INTERVAL_MS);
  }

  private _clearTimer(): void {
    if (this._timer !== null) {
      clearTimeout(this._timer);
      this._timer = null;
    }
  }

  private async _check(generation: number): Promise<void> {
    if (this._checking) return; // No overlapping requests
    if (this._generation !== generation) return; // Stale generation
    this._checking = true;
    try {
      const result = await fetchDeepHealth(this._port, this._token);
      if (this._generation !== generation) return; // Went stale during request
      if (result !== null) {
        this._store.apply(result);
      } else {
        this._store.applyError('Health check failed.');
      }
      this._onChange?.(this._store.current);
    } finally {
      this._checking = false;
    }
  }
}
