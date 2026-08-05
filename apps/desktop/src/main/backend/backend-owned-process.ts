/**
 * Owned process record — Step 21.
 * Groups generation-owned resources for deterministic disposal.
 * Disposal is idempotent.
 * Never serialized, exposed through IPC, or stored in renderer.
 */
import type { Generation } from './backend-generation.js';
import type { BackendProcessWrapper } from './backend-process.js';
import type { BackendClient } from './backend-client.js';
import type { BackendHealthScheduler } from './backend-health-scheduler.js';
import type { BackendStartupParser } from './backend-startup-parser.js';

export interface OwnedProcessRecord {
  readonly generation: Generation;
  process: BackendProcessWrapper | null;
  client: BackendClient | null;
  token: string | null;
  startupParser: BackendStartupParser | null;
  startupTimerHandle: ReturnType<typeof setTimeout> | null;
  shutdownTimerHandle: ReturnType<typeof setTimeout> | null;
  healthScheduler: BackendHealthScheduler | null;
  diagnosticBuffer: string[];
  isDisposed: boolean;
  isDisposing: boolean;
}

/** Create a new owned process record for the given generation. */
export function createOwnedProcess(
  generation: Generation,
  token: string,
): OwnedProcessRecord {
  return {
    generation,
    process: null,
    client: null,
    token,
    startupParser: null,
    startupTimerHandle: null,
    shutdownTimerHandle: null,
    healthScheduler: null,
    diagnosticBuffer: [],
    isDisposed: false,
    isDisposing: false,
  };
}

/**
 * Dispose all resources belonging to an owned process record.
 * Idempotent — safe to call multiple times.
 */
export async function disposeOwnedProcess(
  record: OwnedProcessRecord,
  clearInterval: typeof globalThis.clearInterval,
  clearTimeout: typeof globalThis.clearTimeout,
): Promise<void> {
  if (record.isDisposed || record.isDisposing) return;
  record.isDisposing = true;

  // Stop health scheduler
  if (record.healthScheduler !== null) {
    record.healthScheduler.stop();
    record.healthScheduler = null;
  }

  // Cancel startup parser
  if (record.startupParser !== null) {
    record.startupParser.cancel('lifecycle_disposed');
    record.startupParser = null;
  }

  // Clear startup timer
  if (record.startupTimerHandle !== null) {
    clearTimeout(record.startupTimerHandle);
    record.startupTimerHandle = null;
  }

  // Clear shutdown timer
  if (record.shutdownTimerHandle !== null) {
    clearTimeout(record.shutdownTimerHandle);
    record.shutdownTimerHandle = null;
  }

  // Stop child process
  if (record.process !== null) {
    await record.process.stop(5_000).catch(() => { /* already exited */ });
    record.process = null;
  }

  // Clear client
  record.client = null;

  // Clear token reference (best-effort)
  record.token = null;

  // Clear diagnostic buffer
  record.diagnosticBuffer.length = 0;

  record.isDisposed = true;
  record.isDisposing = false;
}
