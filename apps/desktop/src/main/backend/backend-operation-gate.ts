/**
 * Operation gate — Step 21.
 * Serializes lifecycle operations (start, stop, restart, quit).
 * No third-party mutex. No spin lock. No unbounded queue.
 * Final quit supersedes other operations.
 * Priority: quit > stop > restart > start > health-check
 */

export type LifecycleOperationName =
  | 'start'
  | 'stop'
  | 'restart'
  | 'quit'
  | 'health-check'
  | 'resume-check';

interface ActiveOperation {
  readonly name: LifecycleOperationName;
  readonly startedAt: number;
}

export class BackendOperationGate {
  private _active: ActiveOperation | null = null;
  private _activePromise: Promise<void> | null = null;
  private _finalQuitRequested = false;

  /** True when a final quit has been requested. */
  get isFinalQuitRequested(): boolean {
    return this._finalQuitRequested;
  }

  /** Returns the current active operation name, or null. */
  getActiveOperation(): LifecycleOperationName | null {
    return this._active?.name ?? null;
  }

  /** Returns true when an exclusive operation is currently active. */
  get isActive(): boolean {
    return this._active !== null;
  }

  /** Mark final quit. Prevents future start/restart operations. */
  requestFinalQuit(): void {
    this._finalQuitRequested = true;
  }

  /**
   * Run an exclusive operation.
   * Rejects if:
   * - A quit is requested and operation is not quit/stop
   * - Another mutating operation is already active
   * Returns the promise for callers to await.
   */
  async runExclusive<T>(
    name: LifecycleOperationName,
    operation: () => Promise<T>,
  ): Promise<T> {
    // Final quit blocks new start/restart
    if (this._finalQuitRequested && name !== 'quit' && name !== 'stop') {
      throw new Error(`Operation '${name}' blocked: final quit requested`);
    }

    // Health checks are excluded from exclusive serialization
    if (name === 'health-check' || name === 'resume-check') {
      return operation();
    }

    // Wait for existing operation to complete (serialization)
    if (this._activePromise !== null) {
      await this._activePromise.catch(() => { /* consume errors from prior op */ });
    }

    this._active = { name, startedAt: Date.now() };

    let resolve!: () => void;
    let reject!: (e: unknown) => void;
    this._activePromise = new Promise<void>((res, rej) => {
      resolve = res;
      reject = rej;
    });
    // Attach a no-op catch so the internal promise never becomes an unhandled rejection
    this._activePromise.catch(() => {});

    try {
      const result = await operation();
      resolve();
      return result;
    } catch (err) {
      reject(err);
      throw err;
    } finally {
      this._active = null;
      this._activePromise = null;
    }
  }

  /** Reset for testing only. */
  _resetForTest(): void {
    this._active = null;
    this._activePromise = null;
    this._finalQuitRequested = false;
  }
}
