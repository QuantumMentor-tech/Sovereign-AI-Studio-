/**
 * Backend status store — Step 20.
 * Holds the current sanitized snapshot, enforces transitions,
 * suppresses duplicate unchanged emissions, and emits change events.
 * Never stores token, port, host, PID, or child process references.
 */
import { EventEmitter } from 'node:events';
import type {
  BackendStatusSnapshot,
  BackendCapabilities,
  BackendSafeError,
  BackendRendererStatus,
} from '../../shared/backend-contracts.js';
import { DEFAULT_BACKEND_CAPABILITIES } from '../../shared/backend-contracts.js';

export class BackendStatusStore extends EventEmitter {
  private _snapshot: BackendStatusSnapshot;

  constructor() {
    super();
    this._snapshot = BackendStatusStore.createSnapshot('stopped', {
      canRetry: false,
      canRestart: false,
    });
  }

  static createSnapshot(
    status: BackendRendererStatus,
    opts: {
      service?: string;
      backendVersion?: string | null;
      apiProtocolVersion?: string | null;
      capabilities?: BackendCapabilities | null;
      lastError?: BackendSafeError | null;
      canRetry?: boolean;
      canRestart?: boolean;
    } = {}
  ): BackendStatusSnapshot {
    return Object.freeze({
      status,
      service: opts.service ?? 'sovereign-backend',
      backendVersion: opts.backendVersion ?? null,
      apiProtocolVersion: opts.apiProtocolVersion ?? null,
      capabilities: opts.capabilities ?? null,
      lastError: opts.lastError ?? null,
      canRetry: opts.canRetry ?? false,
      canRestart: opts.canRestart ?? false,
      updatedAt: new Date().toISOString(),
    });
  }

  get current(): BackendStatusSnapshot {
    // Return a frozen clone to prevent mutation
    return Object.freeze({ ...this._snapshot });
  }

  update(next: BackendStatusSnapshot): void {
    const prev = this._snapshot;
    // Suppress duplicate unchanged status emissions (same status, no error change)
    if (
      prev.status === next.status &&
      prev.backendVersion === next.backendVersion &&
      prev.lastError?.code === next.lastError?.code
    ) {
      return;
    }
    this._snapshot = Object.freeze({ ...next });
    this.emit('status-changed', this._snapshot);
  }

  /** Convenience method for transitioning to a new state */
  transition(
    status: BackendRendererStatus,
    opts: Parameters<typeof BackendStatusStore.createSnapshot>[1] = {}
  ): void {
    this.update(BackendStatusStore.createSnapshot(status, opts));
  }
}
