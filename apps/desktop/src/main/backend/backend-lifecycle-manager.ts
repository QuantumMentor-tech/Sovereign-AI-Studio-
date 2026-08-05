/**
 * Backend lifecycle manager — Step 20.
 * Owns token, process, client, health monitoring, restart logic, and shutdown.
 * One instance in Electron main. Operations are serialized.
 * Uses dependency injection for testability.
 */
import { EventEmitter } from 'node:events';
import type { BackendStatusSnapshot, BackendRestartResult } from '../../shared/backend-contracts.js';
import { BackendStatusStore } from './backend-status-store.js';
import { BackendProcessWrapper } from './backend-process.js';
import { BackendClient } from './backend-client.js';
import { generateBackendToken } from './backend-token.js';
import { buildBackendChildEnv } from './backend-environment.js';
import { resolveBackendCommand, isBackendUnavailable } from './backend-command-resolver.js';
import { BackendErrorCodes, getSafeMessage } from './backend-errors.js';
import { backendLog } from './backend-logging.js';

/** Internal lifecycle states (broader than renderer status). */
export type BackendLifecycleState =
  | 'idle'
  | 'starting'
  | 'ready'
  | 'degraded'
  | 'restarting'
  | 'stopping'
  | 'stopped'
  | 'failed'
  | 'unavailable';

/** Health-check interval (10 seconds). */
const HEALTH_INTERVAL_MS = 10_000;
/** Consecutive failures before failed state. */
const MAX_HEALTH_FAILURES = 3;
/** Delay before automatic restart (500ms). */
const AUTO_RESTART_DELAY_MS = 500;
/** Maximum automatic restarts per session. */
const MAX_AUTO_RESTARTS = 1;
/** Restart cooldown (5 seconds). */
const RESTART_COOLDOWN_MS = 5_000;

export interface LifecycleManagerDeps {
  generateToken?: () => string;
  resolveCommand?: typeof resolveBackendCommand;
  createProcess?: () => BackendProcessWrapper;
  createClient?: (port: number, token: string) => BackendClient;
  setInterval?: typeof globalThis.setInterval;
  clearInterval?: typeof globalThis.clearInterval;
  setTimeout?: typeof globalThis.setTimeout;
  clearTimeout?: typeof globalThis.clearTimeout;
}

export class BackendLifecycleManager extends EventEmitter {
  private _state: BackendLifecycleState = 'idle';
  private _statusStore: BackendStatusStore;
  private _process: BackendProcessWrapper | null = null;
  private _client: BackendClient | null = null;
  private _token: string | null = null;
  private _operationPromise: Promise<void> | null = null;
  private _healthTimer: ReturnType<typeof setInterval> | null = null;
  private _healthFailures = 0;
  private _autoRestartCount = 0;
  private _lastRestartTime = 0;
  private _isQuitting = false;
  private readonly _deps: Required<LifecycleManagerDeps>;

  constructor(deps: LifecycleManagerDeps = {}) {
    super();
    this._statusStore = new BackendStatusStore();
    this._statusStore.on('status-changed', (snap: BackendStatusSnapshot) => {
      this.emit('status-changed', snap);
    });
    this._deps = {
      generateToken:  deps.generateToken   ?? generateBackendToken,
      resolveCommand: deps.resolveCommand  ?? resolveBackendCommand,
      createProcess:  deps.createProcess   ?? (() => new BackendProcessWrapper()),
      createClient:   deps.createClient    ?? ((port, token) => new BackendClient({ port, token })),
      setInterval:    deps.setInterval     ?? globalThis.setInterval.bind(globalThis),
      clearInterval:  deps.clearInterval   ?? globalThis.clearInterval.bind(globalThis),
      setTimeout:     deps.setTimeout      ?? globalThis.setTimeout.bind(globalThis),
      clearTimeout:   deps.clearTimeout    ?? globalThis.clearTimeout.bind(globalThis),
    };
  }

  get status(): BackendStatusSnapshot {
    return this._statusStore.current;
  }

  get state(): BackendLifecycleState {
    return this._state;
  }

  // ---------------------------------------------------------------------------
  // Start
  // ---------------------------------------------------------------------------

  async start(): Promise<void> {
    if (this._state !== 'idle' && this._state !== 'stopped' && this._state !== 'failed') {
      return; // Duplicate start prevention
    }
    if (this._operationPromise !== null) return;
    this._operationPromise = this._doStart().finally(() => { this._operationPromise = null; });
    return this._operationPromise;
  }

  private async _doStart(): Promise<void> {
    backendLog.startRequested();
    this._setState('starting');
    this._statusStore.transition('starting', { canRetry: false, canRestart: false });

    // Resolve command
    const commandResult = this._deps.resolveCommand();
    if (isBackendUnavailable(commandResult)) {
      this._setState('unavailable');
      this._statusStore.transition('unavailable', {
        lastError: { code: BackendErrorCodes.EXECUTABLE_UNAVAILABLE, message: getSafeMessage(BackendErrorCodes.EXECUTABLE_UNAVAILABLE) },
        canRetry: false,
        canRestart: false,
      });
      backendLog.startFailed(BackendErrorCodes.EXECUTABLE_UNAVAILABLE);
      return;
    }

    // Generate token
    const token = this._deps.generateToken();
    this._token = token;
    const env = buildBackendChildEnv({ token });

    // Spawn
    const proc = this._deps.createProcess();
    this._process = proc;

    let descriptor;
    try {
      descriptor = await proc.start(commandResult, env, {
        onExit: (code, _signal) => {
          if (this._state === 'ready' || this._state === 'degraded') {
            this._handleUnexpectedExit(code);
          }
        },
      });
    } catch (err) {
      const errCode = err instanceof Error ? err.message : BackendErrorCodes.SPAWN_FAILED;
      this._setState('failed');
      this._token = null;
      this._process = null;
      this._statusStore.transition('failed', {
        lastError: { code: errCode, message: getSafeMessage(errCode as never) },
        canRetry: true,
        canRestart: false,
      });
      backendLog.startFailed(errCode);
      return;
    }

    // Create client
    const client = this._deps.createClient(descriptor.port, token);
    this._client = client;

    // Authenticated readiness verification
    try {
      await client.checkReadiness();
      backendLog.readinessVerified();
    } catch (err) {
      const errCode = err instanceof Error ? err.message : BackendErrorCodes.READINESS_FAILED;
      await this._cleanupAfterFailure(errCode);
      return;
    }

    // Runtime metadata
    let metadata;
    try {
      metadata = await client.getRuntimeMetadata();
    } catch (err) {
      const errCode = err instanceof Error ? err.message : BackendErrorCodes.METADATA_INVALID;
      await this._cleanupAfterFailure(errCode);
      return;
    }

    // Mark ready
    this._setState('ready');
    this._healthFailures = 0;
    this._statusStore.transition('ready', {
      backendVersion: metadata.backendVersion,
      apiProtocolVersion: metadata.apiProtocolVersion,
      capabilities: metadata.capabilities,
      canRestart: true,
      canRetry: false,
    });
    backendLog.ready(metadata.backendVersion, metadata.apiProtocolVersion);
    this._startHealthMonitoring();
  }

  // ---------------------------------------------------------------------------
  // Health monitoring
  // ---------------------------------------------------------------------------

  private _startHealthMonitoring(): void {
    this._stopHealthMonitoring();
    const timer = this._deps.setInterval(async () => {
      if (this._state !== 'ready' && this._state !== 'degraded') {
        this._stopHealthMonitoring();
        return;
      }
      try {
        await this._client!.checkReadiness();
        if (this._state === 'degraded') {
          this._healthFailures = 0;
          this._setState('ready');
          this._statusStore.transition('ready', {
            backendVersion: this._statusStore.current.backendVersion,
            apiProtocolVersion: this._statusStore.current.apiProtocolVersion,
            capabilities: this._statusStore.current.capabilities,
            canRestart: true,
          });
          backendLog.healthRestored();
        } else {
          this._healthFailures = 0;
        }
      } catch {
        this._healthFailures++;
        if (this._healthFailures === 1) {
          this._setState('degraded');
          this._statusStore.transition('degraded', {
            backendVersion: this._statusStore.current.backendVersion,
            apiProtocolVersion: this._statusStore.current.apiProtocolVersion,
            capabilities: this._statusStore.current.capabilities,
            canRestart: true,
            lastError: { code: BackendErrorCodes.HEALTH_FAILED, message: getSafeMessage(BackendErrorCodes.HEALTH_FAILED) },
          });
          backendLog.healthDegraded();
        } else if (this._healthFailures >= MAX_HEALTH_FAILURES) {
          this._stopHealthMonitoring();
          this._setState('failed');
          this._statusStore.transition('failed', {
            lastError: { code: BackendErrorCodes.HEALTH_FAILED, message: getSafeMessage(BackendErrorCodes.HEALTH_FAILED) },
            canRetry: true,
            canRestart: false,
          });
        }
      }
    }, HEALTH_INTERVAL_MS);
    // Use unref so health timer doesn't keep Electron alive
    if (timer && typeof (timer as NodeJS.Timeout).unref === 'function') {
      (timer as NodeJS.Timeout).unref();
    }
    this._healthTimer = timer;
  }

  private _stopHealthMonitoring(): void {
    if (this._healthTimer !== null) {
      this._deps.clearInterval(this._healthTimer);
      this._healthTimer = null;
    }
  }

  // ---------------------------------------------------------------------------
  // Unexpected exit
  // ---------------------------------------------------------------------------

  private _handleUnexpectedExit(code: number | null): void {
    this._stopHealthMonitoring();
    this._client = null;
    const exitCode = BackendErrorCodes.PROCESS_EXITED;
    backendLog.processExited(exitCode);

    if (this._autoRestartCount < MAX_AUTO_RESTARTS && !this._isQuitting) {
      this._autoRestartCount++;
      backendLog.autoRestartRequested(this._autoRestartCount);
      this._token = null;
      this._process = null;
      this._setState('restarting');
      this._statusStore.transition('restarting', { canRestart: false, canRetry: false });
      this._deps.setTimeout(async () => {
        if (!this._isQuitting) await this._doStart();
      }, AUTO_RESTART_DELAY_MS);
    } else {
      this._token = null;
      this._process = null;
      this._setState('failed');
      this._statusStore.transition('failed', {
        lastError: { code: exitCode, message: getSafeMessage(BackendErrorCodes.PROCESS_EXITED) },
        canRetry: true,
        canRestart: false,
      });
    }
  }

  // ---------------------------------------------------------------------------
  // User restart
  // ---------------------------------------------------------------------------

  async restart(): Promise<BackendRestartResult> {
    if (this._isQuitting) {
      return { success: false, status: this._statusStore.current, safeMessage: 'Application is shutting down.' };
    }

    // Cooldown enforcement
    const now = Date.now();
    if (now - this._lastRestartTime < RESTART_COOLDOWN_MS) {
      return { success: false, status: this._statusStore.current, safeMessage: 'Restart cooldown is active. Please wait.' };
    }

    // Serialize restart
    if (this._operationPromise !== null) {
      return { success: false, status: this._statusStore.current, safeMessage: 'Another operation is in progress.' };
    }

    this._lastRestartTime = now;
    backendLog.restartRequested();

    this._operationPromise = this._doRestart().finally(() => { this._operationPromise = null; });
    await this._operationPromise;

    const success = this._state === 'ready';
    return {
      success,
      status: this._statusStore.current,
      safeMessage: success ? 'Backend restarted successfully.' : getSafeMessage(BackendErrorCodes.READINESS_FAILED),
    };
  }

  private async _doRestart(): Promise<void> {
    this._stopHealthMonitoring();
    await this._stopCurrent();
    this._token = null;
    this._process = null;
    this._setState('restarting');
    this._statusStore.transition('restarting', { canRestart: false, canRetry: false });
    await this._doStart();
  }

  // ---------------------------------------------------------------------------
  // Stop
  // ---------------------------------------------------------------------------

  async stop(): Promise<void> {
    if (this._state === 'stopped' || this._state === 'idle') return;
    backendLog.stopRequested();
    this._stopHealthMonitoring();
    await this._stopCurrent();
    this._token = null;
    this._client = null;
    this._setState('stopped');
    this._statusStore.transition('stopped', { canRetry: false, canRestart: false });
    backendLog.stopped();
  }

  private async _stopCurrent(): Promise<void> {
    const proc = this._process;
    if (proc === null) return;
    this._setState('stopping');
    await proc.stop(10_000);
    this._process = null;
  }

  // ---------------------------------------------------------------------------
  // Graceful shutdown
  // ---------------------------------------------------------------------------

  markQuitting(): void {
    this._isQuitting = true;
    this._stopHealthMonitoring();
  }

  // ---------------------------------------------------------------------------
  // Helpers
  // ---------------------------------------------------------------------------

  private _setState(state: BackendLifecycleState): void {
    this._state = state;
  }

  private async _cleanupAfterFailure(errCode: string): Promise<void> {
    await this._stopCurrent().catch(() => {});
    this._token = null;
    this._client = null;
    this._setState('failed');
    this._statusStore.transition('failed', {
      lastError: { code: errCode, message: getSafeMessage(errCode as never) },
      canRetry: true,
      canRestart: false,
    });
    backendLog.startFailed(errCode);
  }
}
