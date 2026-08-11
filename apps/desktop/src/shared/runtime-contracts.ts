/**
 * Runtime adapter renderer-facing contracts — Step 33.
 * No paths. No executable names. No command flags. No prompts in responses.
 */

export type RuntimeState =
  | 'unavailable' | 'available' | 'preparing' | 'ready'
  | 'busy' | 'degraded' | 'failed' | 'stopped';

export type AdapterSupportState =
  | 'supported' | 'not-installed' | 'incompatible' | 'disabled' | 'unknown';

export type CompatibilityState =
  | 'compatible' | 'compatible-with-warning' | 'incompatible' | 'unknown';

export type FinishReason =
  | 'completed' | 'maximum-tokens' | 'cancelled' | 'timeout' | 'runtime-error';

/** Safe adapter info — no executable path. */
export interface AdapterInfo {
  readonly adapter_id: string;
  readonly display_name: string;
  readonly adapter_version: string;
  readonly availability_state: AdapterSupportState;
  readonly runtime_version: string | null;
  readonly supported_package_kinds: string[];
  readonly supported_compute_hints: string[];
  readonly last_probe_at: string | null;
  readonly last_probe_error_code: string | null;
}

/** Probe result — no executable path. */
export interface AdapterProbeResult {
  readonly adapter_id: string;
  readonly availability_state: AdapterSupportState;
  readonly runtime_version: string | null;
  readonly error_code: string | null;
  readonly probed_at: string;
}

/** Model-adapter compatibility. */
export interface ModelCompatibilityResult {
  readonly model_id: string;
  readonly adapter_id: string;
  readonly compatibility_state: CompatibilityState;
  readonly preferred_compute_hint: string | null;
  readonly resource_advisory: string;
  readonly warnings: string[];
}

/**
 * One-shot inference request.
 * Renderer provides: model_id, adapter_id, prompt, max_tokens, temperature.
 * No executable paths. No command flags. No environment.
 */
export interface GenerateOnceRequest {
  readonly model_id: string;
  readonly adapter_id: string;
  readonly prompt: string;
  readonly maximum_new_tokens?: number;
  readonly temperature?: number;
  readonly seed?: number | null;
}

/** Inference result — no prompt echo. No raw command. No paths. */
export interface GenerateOnceResult {
  readonly job_id: string;
  readonly model_id: string;
  readonly adapter_id: string;
  readonly text: string;
  readonly finish_reason: FinishReason;
  readonly generated_token_count: number | null;
  readonly duration_ms: number | null;
  readonly runtime_warnings: string[];
}

/** Runtime coordinator status. */
export interface RuntimeStatus {
  readonly state: RuntimeState;
  readonly active_model_id: string | null;
  readonly active_adapter_id: string | null;
  readonly active_job_id: string | null;
  readonly available_adapters: string[];
  readonly warnings: string[];
}

/** Type guard for GenerateOnceResult. */
export function isGenerateOnceResult(value: unknown): value is GenerateOnceResult {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v.job_id === 'string' &&
    typeof v.text === 'string' &&
    typeof v.finish_reason === 'string'
  );
}

/** Type guard for RuntimeStatus. */
export function isRuntimeStatus(value: unknown): value is RuntimeStatus {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return typeof v.state === 'string';
}
