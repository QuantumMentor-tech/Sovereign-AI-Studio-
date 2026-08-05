/**
 * Power event integration — Step 21.
 * Registers suspend/resume listeners from Electron powerMonitor.
 * Notifies lifecycle manager via callbacks.
 * Supports fake adapters for unit tests.
 * Never registers in renderer or preload.
 */

export interface PowerEventCallbacks {
  onSuspend: () => void;
  onResume: () => void;
}

export interface PowerMonitorAdapter {
  on(event: 'suspend' | 'resume', handler: () => void): void;
  off(event: 'suspend' | 'resume', handler: () => void): void;
}

export class BackendPowerEvents {
  private _registered = false;
  private _suspendHandler: (() => void) | null = null;
  private _resumeHandler: (() => void) | null = null;
  private readonly _adapter: PowerMonitorAdapter | null;

  constructor(adapter?: PowerMonitorAdapter) {
    this._adapter = adapter ?? BackendPowerEvents._getDefaultAdapter();
  }

  private static _getDefaultAdapter(): PowerMonitorAdapter | null {
    try {
      // Only available in Electron main process
      // eslint-disable-next-line @typescript-eslint/no-var-requires
      const { powerMonitor } = require('electron') as { powerMonitor: PowerMonitorAdapter };
      // Verify it has the required methods (graceful fallback for test environments)
      if (typeof powerMonitor?.on !== 'function' || typeof powerMonitor?.off !== 'function') {
        return null;
      }
      return powerMonitor;
    } catch {
      return null;
    }
  }

  /**
   * Register suspend and resume listeners.
   * Safe to call once; subsequent calls are ignored.
   */
  register(callbacks: PowerEventCallbacks): void {
    if (this._registered || this._adapter === null) return;
    this._registered = true;

    this._suspendHandler = () => callbacks.onSuspend();
    this._resumeHandler  = () => callbacks.onResume();

    this._adapter.on('suspend', this._suspendHandler);
    this._adapter.on('resume', this._resumeHandler);
  }

  /** Remove all registered listeners. */
  dispose(): void {
    if (!this._registered || this._adapter === null) return;
    if (this._suspendHandler !== null) {
      this._adapter.off('suspend', this._suspendHandler);
      this._suspendHandler = null;
    }
    if (this._resumeHandler !== null) {
      this._adapter.off('resume', this._resumeHandler);
      this._resumeHandler = null;
    }
    this._registered = false;
  }

  get isRegistered(): boolean {
    return this._registered;
  }
}

/** Create a fake power-monitor adapter for testing. */
export function createFakePowerAdapter(): PowerMonitorAdapter & {
  triggerSuspend: () => void;
  triggerResume:  () => void;
} {
  const handlers: Record<string, Array<() => void>> = {};

  const adapter = {
    on: (event: string, handler: () => void) => {
      if (!handlers[event]) handlers[event] = [];
      handlers[event]!.push(handler);
    },
    off: (event: string, handler: () => void) => {
      if (handlers[event]) {
        handlers[event] = handlers[event]!.filter(h => h !== handler);
      }
    },
    triggerSuspend: () => handlers['suspend']?.forEach(h => h()),
    triggerResume:  () => handlers['resume']?.forEach(h => h()),
  };

  return adapter;
}
