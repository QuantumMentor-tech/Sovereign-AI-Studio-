/**
 * Automatic restart budget — Step 21.
 * Formalizes the one-attempt automatic-restart policy.
 * Manual restart does not replenish the automatic budget.
 * Budget resets only when a new Electron process starts (i.e., never during a session).
 * Never exposed to renderer.
 */

export type RestartSource = 'automatic' | 'manual';

export class BackendRestartBudget {
  private readonly _maxAutomatic: number;
  private _automaticUsed = 0;

  constructor(maxAutomatic = 1) {
    this._maxAutomatic = maxAutomatic;
  }

  /**
   * Returns true when an automatic restart is allowed.
   */
  canAutoRestart(): boolean {
    return this._automaticUsed < this._maxAutomatic;
  }

  /**
   * Consume one automatic restart slot.
   * Throws if no budget remains.
   */
  consumeAutoRestart(): void {
    if (!this.canAutoRestart()) {
      throw new Error('backend_restart_limit_reached');
    }
    this._automaticUsed += 1;
  }

  /**
   * Manual restarts are always allowed while not quitting.
   * Manual restart does NOT replenish the automatic budget.
   */
  canManualRestart(): boolean {
    return true; // No limit on manual restarts
  }

  /** Safe reason code for limit-reached situation. */
  get limitReachedCode(): string {
    return 'backend_restart_limit_reached';
  }

  /** Automatic budget consumed count — internal diagnostics only. */
  get automaticUsed(): number {
    return this._automaticUsed;
  }

  /** Reset for test purposes. */
  _resetForTest(): void {
    this._automaticUsed = 0;
  }
}
