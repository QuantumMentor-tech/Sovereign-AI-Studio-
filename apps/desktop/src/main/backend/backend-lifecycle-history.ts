/**
 * Bounded main-only lifecycle history — Step 21.
 * Maximum 50 records. Sanitized fields only. Never exposed to renderer.
 * No token, host, port, PID, path, or raw error objects.
 */

const MAX_HISTORY_ENTRIES = 50;

export interface LifecycleHistoryEntry {
  readonly event: string;
  readonly state: string;
  readonly revision: number;
  readonly relativeMs: number; // ms since session start
  readonly errorCode: string | null;
  readonly operationName: string | null;
  readonly autoRestartConsumed: boolean;
}

export class BackendLifecycleHistory {
  private readonly _entries: LifecycleHistoryEntry[] = [];
  private readonly _sessionStart: number = Date.now();

  /** Add a new lifecycle event record. */
  record(entry: Omit<LifecycleHistoryEntry, 'relativeMs'>): void {
    const full: LifecycleHistoryEntry = {
      ...entry,
      relativeMs: Date.now() - this._sessionStart,
    };
    this._entries.push(full);
    // Trim to max
    while (this._entries.length > MAX_HISTORY_ENTRIES) {
      this._entries.shift();
    }
  }

  /** Return an immutable snapshot of history entries. */
  snapshot(): readonly LifecycleHistoryEntry[] {
    return Object.freeze([...this._entries]);
  }

  /** Number of entries currently stored. */
  get size(): number {
    return this._entries.length;
  }

  /** Clear all history (called on final disposal). */
  clear(): void {
    this._entries.length = 0;
  }
}
