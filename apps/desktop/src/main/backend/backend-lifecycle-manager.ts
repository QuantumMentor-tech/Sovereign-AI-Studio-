/**
 * Backend lifecycle manager — Step 21 (hardened).
 * Canonical single process supervisor. No second manager.
 *
 * Hardening added in Step 21:
 * - Explicit transition validation
 * - Monotonic process generations + stale-event rejection
 * - Operation gate (serialized start/stop/restart/quit)
 * - Restart budget enforcement
 * - Non-overlapping health scheduler
 * - Suspend/resume power events
 * - Lifecycle history (main-only, bounded)
 * - Monotonic renderer status revisions
 * - Owned-process disposal
 * - Idempotent start and stop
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
import { BackendGeneration } from './backend-generation.js';
import { BackendOperationGate } from './backend-operation-gate.js';
import { BackendRestartBudget } from './backend-restart-budget.js';
import { BackendHealthScheduler, HEALTH_INTERVAL_MS, MAX_CONSECUTIVE_FAILURES } from './backend-health-scheduler.js';
import { BackendPowerEvents } from './backend-power-events.js';
import { BackendLifecycleHistory } from './backend-lifecycle-history.js';
import { canTransition } from './backend-lifecycle-transitions.js';
import type { PowerMonitorAdapter } from './backend-power-events.js';
import type { HealthSchedulerDeps } from './backend-health-scheduler.js';

/** Internal lifecycle states. */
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

/** Restart cooldown (5 seconds). */
const RESTART_COOLDOWN_MS = 5_000;
/** Delay before automatic restart (500ms). */
const AUTO_RESTART_DELAY_MS = 500;

type TimerHandle = ReturnType<typeof globalThis.setTimeout>;
type SetTimer = (callback: (...args: any[]) => void, delay?: number, ...args: any[]) => TimerHandle;
type ClearTimer = (handle: TimerHandle) => void;

export interface LifecycleManagerDeps {
  generateToken?: () => string;
  resolveCommand?: typeof resolveBackendCommand;
  createProcess?: () => BackendProcessWrapper;
  createClient?: (port: number, token: string) => BackendClient;
  setInterval?: SetTimer;
  clearInterval?: ClearTimer;
  setTimeout?: SetTimer;
  clearTimeout?: ClearTimer;
  powerMonitorAdapter?: PowerMonitorAdapter;
}

export class BackendLifecycleManager extends EventEmitter {
  private _state: BackendLifecycleState = 'idle';
  private _statusStore: BackendStatusStore;
  private _generation: BackendGeneration;
  private _gate: BackendOperationGate;
  private _budget: BackendRestartBudget;
  private _history: BackendLifecycleHistory;
  private _powerEvents: BackendPowerEvents;
  private _healthScheduler: BackendHealthScheduler | null = null;

  // Owned per-launch resources
  private _process: BackendProcessWrapper | null = null;
  private _client: BackendClient | null = null;
  private _token: string | null = null;
  private _connectionConfig: { port: number; token: string } | null = null;
  private _restartDelayTimer: ReturnType<typeof setTimeout> | null = null;
  private _dataDir: string | null = null;  // Step 25: trusted data directory

  private _lastRestartTime = 0;
  private readonly _deps: Required<LifecycleManagerDeps>;

  constructor(deps: LifecycleManagerDeps = {}) {
    super();
    this._statusStore = new BackendStatusStore();
    this._statusStore.on('status-changed', (snap: BackendStatusSnapshot) => {
      this.emit('status-changed', snap);
    });

    this._generation = new BackendGeneration();
    this._gate = new BackendOperationGate();
    this._budget = new BackendRestartBudget(1);
    this._history = new BackendLifecycleHistory();
    this._powerEvents = new BackendPowerEvents(deps.powerMonitorAdapter);

    this._deps = {
      generateToken:       deps.generateToken        ?? generateBackendToken,
      resolveCommand:      deps.resolveCommand        ?? resolveBackendCommand,
      createProcess:       deps.createProcess         ?? (() => new BackendProcessWrapper()),
      createClient:        deps.createClient          ?? ((port, token) => new BackendClient({ port, token })),
      setInterval:         deps.setInterval           ?? globalThis.setInterval.bind(globalThis),
      clearInterval:       deps.clearInterval         ?? globalThis.clearInterval.bind(globalThis),
      setTimeout:          deps.setTimeout            ?? globalThis.setTimeout.bind(globalThis),
      clearTimeout:        deps.clearTimeout          ?? globalThis.clearTimeout.bind(globalThis),
      powerMonitorAdapter: deps.powerMonitorAdapter   ?? undefined as never,
    };

    // Register power events
    this._powerEvents.register({
      onSuspend: () => this._handleSuspend(),
      onResume:  () => this._handleResume(),
    });
  }

  get status(): BackendStatusSnapshot {
    return this._statusStore.current;
  }

  get state(): BackendLifecycleState {
    return this._state;
  }

  // ---------------------------------------------------------------------------
  // Start (idempotent)
  // ---------------------------------------------------------------------------

  /** Set the trusted data directory before starting (Step 25). */
  setDataDir(dataDir: string): void {
    this._dataDir = dataDir;
  }

  async start(): Promise<void> {
    // Idempotency: if already started or starting, return early
    if (this._state === 'starting' || this._state === 'restarting') {
      return; // Wait for active operation if needed
    }
    if (this._state === 'ready' || this._state === 'degraded') {
      return; // Already running
    }
    if (this._gate.isFinalQuitRequested) return;

    await this._gate.runExclusive('start', () => this._doStart());
  }

  private async _doStart(): Promise<void> {
    if (this._gate.isFinalQuitRequested) return;

    // Re-check after acquiring gate
    if (this._state === 'ready' || this._state === 'degraded') return;

    backendLog.startRequested();
    if (this._state !== 'restarting') {
      this._transition('starting');
      this._statusStore.transition('starting', { canRetry: false, canRestart: false });
    }

    const gen = this._generation.next();
    this._record('start_requested', gen);

    // Resolve command
    const commandResult = this._deps.resolveCommand();
    if (isBackendUnavailable(commandResult)) {
      if (!this._generation.isCurrent(gen)) return;
      this._transition('unavailable');
      this._statusStore.transition('unavailable', {
        lastError: { code: BackendErrorCodes.EXECUTABLE_UNAVAILABLE, message: getSafeMessage(BackendErrorCodes.EXECUTABLE_UNAVAILABLE) },
        canRetry: false,
        canRestart: false,
      });
      backendLog.startFailed(BackendErrorCodes.EXECUTABLE_UNAVAILABLE);
      this._record('command_unavailable', gen, BackendErrorCodes.EXECUTABLE_UNAVAILABLE);
      return;
    }

    // Generate fresh token for this generation
    const token = this._deps.generateToken();
    this._token = token;
    const env = buildBackendChildEnv({
      token,
      ...(this._dataDir !== null ? { dataDir: this._dataDir } : {}),
    });

    // Spawn child
    const proc = this._deps.createProcess();
    this._process = proc;

    let descriptor;
    try {
      descriptor = await proc.start(commandResult, env, {
        onExit: (code, _signal) => {
          // Only handle exit for current generation
          if (!this._generation.isCurrent(gen)) return;
          if (this._state === 'ready' || this._state === 'degraded') {
            this._handleUnexpectedExit(gen, code);
          }
        },
      });
    } catch (err) {
      if (!this._generation.isCurrent(gen)) return; // Stale — cancelled
      const errCode = err instanceof Error ? err.message : BackendErrorCodes.SPAWN_FAILED;
      this._disposeCurrentProcess();
      this._transition('failed');
      this._statusStore.transition('failed', {
        lastError: { code: errCode, message: getSafeMessage(errCode as never) },
        canRetry: true,
        canRestart: false,
      });
      backendLog.startFailed(errCode);
      this._record('start_failed', gen, errCode);
      return;
    }

    if (!this._generation.isCurrent(gen)) {
      // Process started but we were superseded — stop it
      await proc.stop(5_000).catch(() => {});
      return;
    }

    // Create client
    const client = this._deps.createClient(descriptor.port, token);
    this._client = client;
    this._connectionConfig = { port: descriptor.port, token };

    // Authenticated readiness
    try {
      await client.checkReadiness();
      backendLog.readinessVerified();
    } catch (err) {
      if (!this._generation.isCurrent(gen)) return;
      const errCode = err instanceof Error ? err.message : BackendErrorCodes.READINESS_FAILED;
      await this._cleanupAfterFailure(gen, errCode);
      return;
    }

    if (!this._generation.isCurrent(gen)) return;

    // Runtime metadata
    let metadata;
    try {
      metadata = await client.getRuntimeMetadata();
    } catch (err) {
      if (!this._generation.isCurrent(gen)) return;
      const errCode = err instanceof Error ? err.message : BackendErrorCodes.METADATA_INVALID;
      await this._cleanupAfterFailure(gen, errCode);
      return;
    }

    if (!this._generation.isCurrent(gen)) return;

    // Mark ready
    this._transition('ready');
    this._statusStore.transition('ready', {
      backendVersion: metadata.backendVersion,
      apiProtocolVersion: metadata.apiProtocolVersion,
      capabilities: metadata.capabilities,
      canRestart: true,
      canRetry: false,
    });
    backendLog.ready(metadata.backendVersion, metadata.apiProtocolVersion);
    this._record('start_succeeded', gen);

    // Start health monitoring for this generation
    this._startHealthScheduler(gen);
  }

  // ---------------------------------------------------------------------------
  // Health scheduler
  // ---------------------------------------------------------------------------

  private _startHealthScheduler(gen: number): void {
    this._stopHealthScheduler();

    const scheduler = new BackendHealthScheduler(
      {
        runCheck: async (checkGen) => {
          if (!this._generation.isCurrent(checkGen)) return 'healthy'; // Stale — ignore
          if (this._client === null) return 'unhealthy';
          try {
            await this._client.checkReadiness();
            return 'healthy';
          } catch {
            return 'unhealthy';
          }
        },
        onResult: (checkGen, result, failures) => {
          if (!this._generation.isCurrent(checkGen)) return; // Stale
          this._handleHealthResult(result, failures);
        },
      },
      {
        setInterval:  this._deps.setInterval,
        clearInterval: this._deps.clearInterval,
        setTimeout:   this._deps.setTimeout,
        clearTimeout: this._deps.clearTimeout,
      }
    );

    scheduler.start(gen);
    this._healthScheduler = scheduler;
  }

  private _stopHealthScheduler(): void {
    if (this._healthScheduler !== null) {
      this._healthScheduler.stop();
      this._healthScheduler = null;
    }
  }

  private _handleHealthResult(result: 'healthy' | 'unhealthy', failures: number): void {
    if (result === 'healthy') {
      if (this._state === 'degraded') {
        this._transition('ready');
        this._statusStore.transition('ready', {
          backendVersion: this._statusStore.current.backendVersion,
          apiProtocolVersion: this._statusStore.current.apiProtocolVersion,
          capabilities: this._statusStore.current.capabilities,
          canRestart: true,
        });
        backendLog.healthRestored();
        this._record('health_recovered', this._generation.current);
      }
      return;
    }

    // Unhealthy
    if (failures === 1 && this._state === 'ready') {
      this._transition('degraded');
      this._statusStore.transition('degraded', {
        backendVersion: this._statusStore.current.backendVersion,
        apiProtocolVersion: this._statusStore.current.apiProtocolVersion,
        capabilities: this._statusStore.current.capabilities,
        canRestart: true,
        lastError: { code: BackendErrorCodes.HEALTH_FAILED, message: getSafeMessage(BackendErrorCodes.HEALTH_FAILED) },
      });
      backendLog.healthDegraded();
      this._record('health_degraded', this._generation.current, BackendErrorCodes.HEALTH_FAILED);
    } else if (failures >= MAX_CONSECUTIVE_FAILURES) {
      this._stopHealthScheduler();
      this._transition('failed');
      this._statusStore.transition('failed', {
        lastError: { code: BackendErrorCodes.HEALTH_FAILED, message: getSafeMessage(BackendErrorCodes.HEALTH_FAILED) },
        canRetry: true,
        canRestart: false,
      });
      this._record('health_failed_terminal', this._generation.current, BackendErrorCodes.HEALTH_FAILED);
    }
  }

  // ---------------------------------------------------------------------------
  // Unexpected exit
  // ---------------------------------------------------------------------------

  private _handleUnexpectedExit(gen: number, _code: number | null): void {
    if (!this._generation.isCurrent(gen)) return; // Stale

    this._stopHealthScheduler();
    this._client = null;
    const exitCode = BackendErrorCodes.PROCESS_EXITED;
    backendLog.processExited(exitCode);
    this._record('unexpected_exit', gen, exitCode);

    if (this._budget.canAutoRestart() && !this._gate.isFinalQuitRequested) {
      this._budget.consumeAutoRestart();
      backendLog.autoRestartRequested(this._budget.automaticUsed);
      this._token = null;
      this._connectionConfig = null;
      this._process = null;
      this._transition('restarting');
      this._statusStore.transition('restarting', { canRestart: false, canRetry: false });

      const capturedGen = gen;
      const timer = this._deps.setTimeout(async () => {
        if (!this._generation.isCurrent(capturedGen) || this._gate.isFinalQuitRequested) return;
        await this._gate.runExclusive('restart', () => this._doStart()).catch(() => {});
      }, AUTO_RESTART_DELAY_MS);

      if (timer && typeof (timer as NodeJS.Timeout).unref === 'function') {
        (timer as NodeJS.Timeout).unref();
      }
      this._restartDelayTimer = timer;
    } else {
      this._token = null;
      this._connectionConfig = null;
      this._process = null;
      this._transition('failed');
      this._statusStore.transition('failed', {
        lastError: { code: exitCode, message: getSafeMessage(BackendErrorCodes.PROCESS_EXITED) },
        canRetry: true,
        canRestart: false,
      });
      this._record('start_failed', gen, BackendErrorCodes.RESTART_LIMIT_REACHED);
    }
  }

  // ---------------------------------------------------------------------------
  // User restart
  // ---------------------------------------------------------------------------

  async restart(): Promise<BackendRestartResult> {
    if (this._gate.isFinalQuitRequested) {
      return { success: false, status: this._statusStore.current, safeMessage: 'Application is shutting down.' };
    }

    const now = Date.now();
    if (now - this._lastRestartTime < RESTART_COOLDOWN_MS) {
      return { success: false, status: this._statusStore.current, safeMessage: 'Restart cooldown is active. Please wait.' };
    }

    if (this._gate.isActive) {
      return { success: false, status: this._statusStore.current, safeMessage: 'Another operation is in progress.' };
    }

    // Block restart when starting or restarting or stopping
    if (this._state === 'starting' || this._state === 'restarting' || this._state === 'stopping') {
      return { success: false, status: this._statusStore.current, safeMessage: 'Another operation is in progress.' };
    }

    this._lastRestartTime = now;
    backendLog.restartRequested();
    this._record('restart_requested', this._generation.current);

    await this._gate.runExclusive('restart', () => this._doRestart()).catch(() => {});

    const success = this._state === 'ready';
    return {
      success,
      status: this._statusStore.current,
      safeMessage: success ? 'Backend restarted successfully.' : getSafeMessage(BackendErrorCodes.READINESS_FAILED),
    };
  }

  private async _doRestart(): Promise<void> {
    this._stopHealthScheduler();
    this._clearRestartDelayTimer();
    this._generation.invalidate(); // Stale all previous callbacks
    await this._stopCurrentProcess();
    this._token = null;
    this._connectionConfig = null;
    this._process = null;
    this._client = null;
    this._transition('restarting');
    this._statusStore.transition('restarting', { canRestart: false, canRetry: false });
    await this._doStart();
  }

  // ---------------------------------------------------------------------------
  // Stop (idempotent)
  // ---------------------------------------------------------------------------

  async stop(): Promise<void> {
    if (this._state === 'stopped' || this._state === 'idle') return;

    await this._gate.runExclusive('stop', () => this._doStop());
  }

  private async _doStop(): Promise<void> {
    if (this._state === 'stopped' || this._state === 'idle') return;

    backendLog.stopRequested();
    this._record('stop_requested', this._generation.current);
    this._stopHealthScheduler();
    this._clearRestartDelayTimer();
    this._generation.invalidate(); // Stale all pending callbacks

    if (canTransition(this._state, 'stopping')) {
      this._transition('stopping');
    }

    await this._stopCurrentProcess();

    this._token = null;
    this._connectionConfig = null;
    this._client = null;
    this._transition('stopped');
    this._statusStore.transition('stopped', { canRetry: false, canRestart: false });
    backendLog.stopped();
    this._record('stop_succeeded', this._generation.current);
  }

  // ---------------------------------------------------------------------------
  // Graceful shutdown (application quit)
  // ---------------------------------------------------------------------------

  markQuitting(): void {
    this._gate.requestFinalQuit();
    this._stopHealthScheduler();
    this._clearRestartDelayTimer();
  }

  // ---------------------------------------------------------------------------
  // Suspend / Resume
  // ---------------------------------------------------------------------------

  private _handleSuspend(): void {
    if (this._state !== 'ready' && this._state !== 'degraded') return;
    this._healthScheduler?.pause();
    this._record('suspend', this._generation.current);
  }

  private _handleResume(): void {
    if (this._gate.isFinalQuitRequested) return;
    if (this._state !== 'ready' && this._state !== 'degraded') return;
    const gen = this._generation.current;
    this._healthScheduler?.resume(gen);
    this._record('resume', gen);
  }

  // ---------------------------------------------------------------------------
  // Disposal
  // ---------------------------------------------------------------------------

  dispose(): void {
    this._powerEvents.dispose();
    this._stopHealthScheduler();
    this._clearRestartDelayTimer();
    this._generation.invalidate();
    this._history.clear();
  }

  // ---------------------------------------------------------------------------
  // Internal helpers
  // ---------------------------------------------------------------------------

  private _transition(to: BackendLifecycleState): void {
    // Log invalid transitions in debug but don't throw in production
    if (!canTransition(this._state, to)) {
      backendLog.startFailed(`invalid_transition_${this._state}_to_${to}`);
    }
    this._state = to;
  }

  private async _stopCurrentProcess(): Promise<void> {
    const proc = this._process;
    if (proc === null) return;
    this._process = null;
    await proc.stop(10_000);
  }

  private _disposeCurrentProcess(): void {
    this._token = null;
    this._connectionConfig = null;
    this._process = null;
    this._client = null;
  }

  private _clearRestartDelayTimer(): void {
    if (this._restartDelayTimer !== null) {
      this._deps.clearTimeout(this._restartDelayTimer);
      this._restartDelayTimer = null;
    }
  }

  private async _cleanupAfterFailure(gen: number, errCode: string): Promise<void> {
    if (!this._generation.isCurrent(gen)) return;
    await this._stopCurrentProcess().catch(() => {});
    this._disposeCurrentProcess();
    this._transition('failed');
    this._statusStore.transition('failed', {
      lastError: { code: errCode, message: getSafeMessage(errCode as never) },
      canRetry: true,
      canRestart: false,
    });
    backendLog.startFailed(errCode);
    this._record('start_failed', gen, errCode);
  }

  private _record(event: string, gen: number, errorCode?: string): void {
    this._history.record({
      event,
      state: this._state,
      revision: this._statusStore.revision,
      errorCode: errorCode ?? null,
      operationName: this._gate.getActiveOperation(),
      autoRestartConsumed: this._budget.automaticUsed > 0,
    });
  }

  /** Main-only access to lifecycle history for testing/diagnostics. */
  _getHistorySnapshot() {
    return this._history.snapshot();
  }

  /** Main-process-only access for typed backend IPC clients. */
  getReadyConnectionConfig(): { port: number; token: string } | null {
    if (this._state !== 'ready' && this._state !== 'degraded') return null;
    return this._connectionConfig ? { ...this._connectionConfig } : null;
  }

  /**
   * Main-process-only capability: run a callback with the current authenticated backend client.
   * Rejects when backend is not ready or client is stale.
   */
  async withReadyBackendClient<T>(
    callback: (client: import('./backend-client.js').BackendClient) => Promise<T>
  ): Promise<T> {
    if (this._state !== 'ready' && this._state !== 'degraded') {
      throw new Error('backend_not_ready');
    }
    if (this._client === null) {
      throw new Error('backend_not_ready');
    }
    const capturedClient = this._client;
    const capturedGen = this._generation.current;
    const result = await callback(capturedClient);
    if (!this._generation.isCurrent(capturedGen)) {
      throw new Error('backend_stale_client');
    }
    return result;
  }
}
