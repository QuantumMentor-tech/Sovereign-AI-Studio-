/**
 * Backend renderer-facing contracts — Step 20.
 * All types are readonly. No secrets. No internal process details.
 * These are the ONLY shapes the renderer may receive.
 */

/** Approved renderer-facing lifecycle status labels. */
export type BackendRendererStatus =
  | 'starting'
  | 'ready'
  | 'degraded'
  | 'restarting'
  | 'stopping'
  | 'stopped'
  | 'failed'
  | 'unavailable';

/** Approved capability state values. */
export type BackendCapabilityState =
  | 'ready'
  | 'not-configured'
  | 'disabled'
  | 'unavailable';

/** Capability status for each planned backend subsystem. */
export interface BackendCapabilities {
  readonly database: BackendCapabilityState;
  readonly models: BackendCapabilityState;
  readonly providers: BackendCapabilityState;
  readonly agents: BackendCapabilityState;
  readonly tools: BackendCapabilityState;
  readonly memory: BackendCapabilityState;
}

/** Safe error information exposed to the renderer. */
export interface BackendSafeError {
  /** Stable public error code */
  readonly code: string;
  /** Safe human-readable message */
  readonly message: string;
}

/**
 * Immutable sanitized backend status snapshot.
 * Never contains: token, host, port, PID, command, environment, raw logs.
 */
export interface BackendStatusSnapshot {
  readonly revision: number;       // Monotonic renderer-safe revision (starts at 1)
  readonly status: BackendRendererStatus;
  readonly service: string;
  readonly backendVersion: string | null;
  readonly apiProtocolVersion: string | null;
  readonly capabilities: BackendCapabilities | null;
  readonly lastError: BackendSafeError | null;
  readonly canRetry: boolean;
  readonly canRestart: boolean;
  readonly updatedAt: string; // ISO 8601 timestamp
}

/** Result returned to the renderer after a restart attempt. */
export interface BackendRestartResult {
  readonly success: boolean;
  readonly status: BackendStatusSnapshot;
  readonly safeMessage: string;
}

/** Safe runtime metadata exposed to the renderer (subset of backend response). */
export interface BackendRuntimeMetadata {
  readonly backendVersion: string;
  readonly apiProtocolVersion: string;
  readonly service: string;
  readonly capabilities: BackendCapabilities;
}

/** Default capabilities for when the backend is not yet configured. */
export const DEFAULT_BACKEND_CAPABILITIES: BackendCapabilities = {
  database: 'not-configured',
  models: 'not-configured',
  providers: 'disabled',
  agents: 'not-configured',
  tools: 'not-configured',
  memory: 'not-configured',
} as const;
