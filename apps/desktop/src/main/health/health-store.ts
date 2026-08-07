/**
 * Health store — Step 24.
 * Holds current sanitized snapshot and bounded history (50).
 * Memory-only. Never persisted. Never exposed as full history.
 */
import type { HealthSnapshot } from '../../shared/health-contracts.js';
import { INITIAL_HEALTH_SNAPSHOT } from '../../shared/health-contracts.js';
import type { RawDeepHealth } from './backend-health-client.js';

const MAX_HISTORY = 50;

export class HealthStore {
  private _current: HealthSnapshot = INITIAL_HEALTH_SNAPSHOT;
  private _revision = 0;
  private readonly _history: HealthSnapshot[] = [];

  get current(): HealthSnapshot { return this._current; }

  /** Apply a new deep health response from the backend. */
  apply(raw: RawDeepHealth): void {
    this._revision++;
    const snap: HealthSnapshot = {
      revision: this._revision,
      overall_status: raw.overall_status,
      checked_at: raw.checked_at,
      components: raw.components,
      safe_metrics: raw.metrics,
      last_error: null,
      can_refresh: true,
    };
    this._history.push(snap);
    if (this._history.length > MAX_HISTORY) this._history.shift();
    this._current = snap;
  }

  /** Apply an error result (backend unavailable, timeout, etc.). */
  applyError(safeMessage: string): void {
    this._revision++;
    const snap: HealthSnapshot = {
      revision: this._revision,
      overall_status: 'unavailable',
      checked_at: new Date().toISOString(),
      components: [],
      safe_metrics: {},
      last_error: safeMessage,
      can_refresh: true,
    };
    this._history.push(snap);
    if (this._history.length > MAX_HISTORY) this._history.shift();
    this._current = snap;
  }

  /** Mark health as unavailable (backend offline). */
  markUnavailable(): void {
    this.applyError('Backend is not available.');
  }

  reset(): void {
    this._current = INITIAL_HEALTH_SNAPSHOT;
    this._history.length = 0;
  }
}
