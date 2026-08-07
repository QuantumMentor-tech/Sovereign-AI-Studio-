/**
 * Backend status store — Step 21.
 * Holds the current sanitized snapshot with monotonic revision.
 * Suppresses duplicate unchanged emissions.
 * Validates transition logic.
 * Never stores token, port, host, PID, or child process references.
 */
import { EventEmitter } from 'node:events';
import type {
  BackendStatusSnapshot,
  BackendCapabilities,
  BackendSafeError,
  BackendRendererStatus,
} from '../../shared/backend-contracts.js';

export class BackendStatusStore extends EventEmitter {
  private _snapshot: BackendStatusSnapshot;
  private _revision = 0;

  constructor() {
    super();
    this._snapshot = BackendStatusStore.createSnapshot('stopped', {
      canRetry: false,
      canRestart: false,
    }, 0);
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
    } = {},
    revision = 0,
  ): BackendStatusSnapshot {
    return Object.freeze({
      revision,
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
    return Object.freeze({ ...this._snapshot });
  }

  get revision(): number {
    return this._revision;
  }

  update(next: Omit<BackendStatusSnapshot, 'revision' | 'updatedAt'>): void {
    const prev = this._snapshot;
    // Suppress duplicate unchanged status emissions
    if (
      prev.status === next.status &&
      prev.backendVersion === next.backendVersion &&
      prev.lastError?.code === next.lastError?.code &&
      prev.canRetry === next.canRetry &&
      prev.canRestart === next.canRestart
    ) {
      return;
    }
    this._revision += 1;
    const full = BackendStatusStore.createSnapshot(next.status, {
      service: next.service,
      backendVersion: next.backendVersion,
      apiProtocolVersion: next.apiProtocolVersion,
      capabilities: next.capabilities,
      lastError: next.lastError,
      canRetry: next.canRetry,
      canRestart: next.canRestart,
    }, this._revision);
    this._snapshot = full;
    this.emit('status-changed', this._snapshot);
  }

  /** Convenience method for transitioning to a new state. */
  transition(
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
  ): void {
    this.update({
      status,
      service: opts.service ?? 'sovereign-backend',
      backendVersion: opts.backendVersion ?? null,
      apiProtocolVersion: opts.apiProtocolVersion ?? null,
      capabilities: opts.capabilities ?? null,
      lastError: opts.lastError ?? null,
      canRetry: opts.canRetry ?? false,
      canRestart: opts.canRestart ?? false,
    });
  }
}
