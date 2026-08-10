/**
 * Hardware capability renderer-facing contracts — Step 31.
 * No paths. No serials. No hostnames. No UUIDs from hardware.
 * No MACs. No IPs. No usernames.
 */

export type DeviceKind = 'cpu' | 'gpu' | 'accelerator';
export type ComputeBackendHint = 'cpu' | 'cuda' | 'rocm' | 'metal' | 'directml' | 'unknown';
export type ConfidenceLevel = 'verified' | 'reported' | 'inferred' | 'unknown';
export type SupportState = 'detected' | 'not-detected' | 'unavailable' | 'unknown';
export type SovereignSupportState = 'supported' | 'not-yet-supported' | 'unsupported' | 'unknown';
export type ResourceTier = 'constrained' | 'standard' | 'capable' | 'high-capacity' | 'unknown';

export interface CpuCapability {
  readonly architecture: string;
  readonly logical_core_count: number | null;
  readonly physical_core_count: number | null;
  readonly vendor: string | null;
  readonly model_name: string | null;
  readonly instruction_set_hints: string[];
  readonly confidence: ConfidenceLevel;
}

export interface MemoryCapability {
  readonly total_bytes: number | null;
  readonly available_bytes: number | null;
  readonly availability_confidence: ConfidenceLevel;
}

export interface StorageCapability {
  readonly free_bytes: number | null;
  readonly total_bytes: number | null;
  readonly usage_percentage: number | null;
  readonly confidence: ConfidenceLevel;
}

export interface DeviceCapability {
  /** Session-local synthetic ID, e.g. "gpu-0". Never a hardware UUID. */
  readonly device_id: string;
  readonly device_kind: DeviceKind;
  readonly vendor: string | null;
  readonly name: string | null;
  readonly memory_total_bytes: number | null;
  readonly compute_backend_hint: ComputeBackendHint;
  readonly detection_status: SupportState;
  readonly runtime_available: boolean;
  readonly sovereign_runtime_support: SovereignSupportState;
  readonly confidence: ConfidenceLevel;
  readonly warnings: string[];
}

export interface RuntimeHints {
  readonly cpu_execution_possible: boolean;
  readonly accelerator_detected: boolean;
  readonly accelerator_runtime_verified: boolean;
  readonly model_runtime_installed: boolean;
  readonly local_inference_ready: boolean;
}

export interface HardwareSnapshot {
  readonly snapshot_revision: number;
  readonly detected_at: string;
  readonly platform: string;
  readonly platform_version: string | null;
  readonly cpu: CpuCapability;
  readonly memory: MemoryCapability;
  readonly storage: StorageCapability;
  readonly devices: DeviceCapability[];
  readonly runtime_hints: RuntimeHints;
  readonly resource_tier: ResourceTier;
  readonly warnings: string[];
}

export interface HardwareRefreshResult {
  readonly snapshot: HardwareSnapshot;
  readonly from_cache: boolean;
  readonly refresh_duration_ms: number | null;
}

/** Type guard for HardwareRefreshResult. */
export function isHardwareRefreshResult(value: unknown): value is HardwareRefreshResult {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    'snapshot' in v &&
    typeof v.snapshot === 'object' &&
    v.snapshot !== null &&
    typeof (v.snapshot as Record<string, unknown>).snapshot_revision === 'number'
  );
}

/** Format bytes for display. */
export function formatBytes(bytes: number | null): string {
  if (bytes === null || bytes === undefined) return 'Unknown';
  const gib = bytes / (1024 ** 3);
  if (gib >= 1) return `${gib.toFixed(1)} GiB`;
  const mib = bytes / (1024 ** 2);
  if (mib >= 1) return `${mib.toFixed(1)} MiB`;
  return `${bytes} B`;
}
