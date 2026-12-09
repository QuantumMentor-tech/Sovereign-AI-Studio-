/**
 * Backend process wrapper — Step 20.
 * Spawns the child, attaches stdout parser, redacts stderr,
 * tracks exit, enforces timeouts.
 * Never exposes raw child process to renderer-facing code.
 */
import { spawn } from 'node:child_process';
import type { ChildProcess } from 'node:child_process';
import { BackendStartupParser } from './backend-startup-parser.js';
import { backendLog, redactStderrLine } from './backend-logging.js';
import type { BackendStartupDescriptor } from '../../shared/backend-protocol.js';
import type { BackendLaunchPlan } from './backend-command-resolver.js';

/** Default startup timeout (20 seconds). */
const DEFAULT_STARTUP_TIMEOUT_MS = 20_000;
/** Default shutdown timeout (10 seconds). */
const DEFAULT_SHUTDOWN_TIMEOUT_MS = 10_000;
/** Maximum stderr ring-buffer lines. */
const MAX_STDERR_LINES = 100;

export interface BackendProcessEvents {
  onExit: (code: number | null, signal: string | null) => void;
}

export class BackendProcessWrapper {
  private _child: ChildProcess | null = null;
  private _stderrBuffer: string[] = [];
  private _started = false;
  private _stopped = false;

  /** Launch the backend child process. Returns the validated startup descriptor. */
  async start(
    plan: BackendLaunchPlan,
    env: NodeJS.ProcessEnv,
    events: BackendProcessEvents,
    startupTimeoutMs = DEFAULT_STARTUP_TIMEOUT_MS,
  ): Promise<BackendStartupDescriptor> {
    if (this._started) throw new Error('backend_spawn_failed');
    this._started = true;

    let child: ChildProcess;
    try {
      child = spawn(plan.executable, [...plan.args], {
        cwd: plan.workingDirectory,
        env,
        shell: false,
        stdio: ['ignore', 'pipe', 'pipe'],
        windowsHide: true,
        detached: false,
      });
    } catch (err) {
      this._started = false;
      throw new Error('backend_spawn_failed');
    }

    this._child = child;
    backendLog.processSpawned();

    // The fixed development command starts Python through `uv`, so on Windows
    // the descriptor PID belongs to uv's child rather than this wrapper process.
    const parser = new BackendStartupParser();
    parser.startTimeout(startupTimeoutMs);

    // Pipe stdout to parser
    child.stdout?.on('data', (chunk: Buffer) => parser.feedChunk(chunk));

    // Pipe stderr to redacted ring buffer (never to renderer)
    child.stderr?.on('data', (chunk: Buffer) => {
      const lines = chunk.toString('utf8').split('\n');
      for (const line of lines) {
        const redacted = redactStderrLine(line);
        if (redacted.trim()) {
          this._stderrBuffer.push(redacted);
          if (this._stderrBuffer.length > MAX_STDERR_LINES) {
            this._stderrBuffer.shift();
          }
        }
      }
    });

    // Handle exit
    child.on('exit', (code, signal) => {
      if (!this._stopped) {
        events.onExit(code, signal);
      }
    });

    // Wait for descriptor
    let descriptor: BackendStartupDescriptor;
    try {
      const result = await parser.promise;
      descriptor = result.descriptor;
    } catch (err) {
      // Kill child if startup parsing failed
      await this.stop(DEFAULT_SHUTDOWN_TIMEOUT_MS);
      throw err;
    }

    backendLog.descriptorReceived();
    return descriptor;
  }

  /** Stop the child process gracefully, escalating to SIGKILL if needed. */
  async stop(timeoutMs = DEFAULT_SHUTDOWN_TIMEOUT_MS): Promise<void> {
    this._stopped = true;
    const child = this._child;
    if (child === null || child.exitCode !== null || child.killed) return;

    return new Promise<void>((resolve) => {
      const timer = setTimeout(() => {
        if (!child.killed) {
          child.kill('SIGKILL');
        }
        resolve();
      }, timeoutMs);

      child.once('exit', () => {
        clearTimeout(timer);
        resolve();
      });

      try {
        child.kill(process.platform === 'win32' ? undefined : 'SIGTERM');
      } catch {
        // Already exited
      }
    });
  }

  get pid(): number | undefined {
    return this._child?.pid;
  }

  get isRunning(): boolean {
    return this._child !== null && this._child.exitCode === null && !this._child.killed;
  }

  /** Access the redacted stderr ring buffer for main-process diagnostics only. */
  getStderrBuffer(): readonly string[] {
    return [...this._stderrBuffer];
  }
}
