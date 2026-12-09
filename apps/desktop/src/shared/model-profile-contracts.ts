/**
 * Model profile renderer-facing contracts — Step 34.
 * No paths. No prompts. No executable names. No environment variables.
 */

export type ComputeMode = 'cpu' | 'automatic' | 'accelerator-preferred';
export type ProfileStatus = 'active' | 'archived';
export type ProfileCompatibilityState =
  | 'compatible' | 'compatible-with-warning' | 'incompatible' | 'unknown';

/** Model family (groups related quantized variants). */
export interface ModelFamily {
  readonly family_id: string;
  readonly project_id: string;
  readonly name: string;
  readonly description: string | null;
  readonly architecture_hint: string | null;
  readonly parameter_count: number | null;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
}

export interface ModelFamilyCreateRequest {
  readonly project_id: string;
  readonly name: string;
  readonly description?: string | null;
  readonly architecture_hint?: string | null;
}

export interface ModelFamilyUpdateRequest {
  readonly name?: string;
  readonly description?: string | null;
  readonly architecture_hint?: string | null;
}

export interface ModelVariantUpdateRequest {
  readonly quantization?: string;
  readonly family_id?: string | null;
}

/** Model variant with quantization metadata. */
export interface ModelVariant {
  readonly variant_id: string;
  readonly family_id: string | null;
  readonly model_id: string;
  readonly quantization: string;
  readonly quantization_original_label: string | null;
  readonly quantization_confidence: 'verified' | 'reported' | 'inferred' | 'unknown';
  readonly runtime_compatibility: string[];
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
}

/** Reusable runtime profile. No prompts. No executable paths. */
export interface ModelProfile {
  readonly profile_id: string;
  readonly model_id: string;
  readonly name: string;
  readonly description: string | null;
  readonly runtime_adapter_id: string;
  readonly compute_mode: ComputeMode;
  readonly context_size: number;
  readonly cpu_threads: number;
  readonly batch_size: number;
  readonly gpu_offload_layers: number;
  readonly memory_map_enabled: boolean;
  readonly memory_lock_enabled: boolean;
  readonly execution_timeout_seconds: number;
  readonly status: ProfileStatus;
  readonly is_default: boolean;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

/** Create profile request. No paths, no prompts. */
export interface ProfileCreateRequest {
  readonly name: string;
  readonly description?: string | null;
  readonly runtime_adapter_id: string;
  readonly compute_mode: ComputeMode;
  readonly context_size: number;
  readonly cpu_threads: number;
  readonly batch_size: number;
  readonly gpu_offload_layers: number;
  readonly memory_map_enabled: boolean;
  readonly memory_lock_enabled: boolean;
  readonly execution_timeout_seconds: number;
}

/** Update profile request. No paths, no prompts. */
export interface ProfileUpdateRequest {
  readonly name?: string;
  readonly description?: string | null;
  readonly compute_mode?: ComputeMode;
  readonly context_size?: number;
  readonly cpu_threads?: number;
  readonly batch_size?: number;
  readonly gpu_offload_layers?: number;
  readonly memory_map_enabled?: boolean;
  readonly memory_lock_enabled?: boolean;
  readonly execution_timeout_seconds?: number;
  readonly expected_revision: number;
}

/** Profile compatibility result. */
export interface ProfileCompatibilityResult {
  readonly profile_id: string;
  readonly model_id: string;
  readonly compatibility_state: ProfileCompatibilityState;
  readonly warnings: string[];
  readonly reasons: string[];
}

/** Memory estimate — advisory only, never guaranteed. */
export interface MemoryEstimate {
  readonly model_id: string;
  readonly estimated_minimum_bytes: number | null;
  readonly estimated_recommended_bytes: number | null;
  readonly confidence: string;
  readonly assumptions: string[];
}

/** Hardware-aware recommendation — advisory only. User must approve. */
export interface ProfileRecommendation {
  readonly recommendation_id: string;
  readonly model_id: string;
  readonly resource_tier: string | null;
  readonly suggested_compute_mode: ComputeMode | null;
  readonly suggested_context_size: number | null;
  readonly suggested_cpu_threads: number | null;
  readonly suggested_batch_size: number | null;
  readonly suggested_gpu_offload_layers: number | null;
  readonly memory_map_recommended: boolean | null;
  readonly warnings: string[];
  readonly reasons: string[];
  readonly confidence: string;
  readonly expires_at: string;
}

/** Profile test result — no prompt echo. */
export interface ProfileTestResult {
  readonly job_id: string;
  readonly profile_id: string;
  readonly status: string;
  readonly finish_reason: string | null;
  readonly duration_ms: number | null;
  readonly warnings: string[];
  readonly compatibility_state: ProfileCompatibilityState;
}

export interface ProfileStatusResult {
  readonly profile_id: string;
  readonly status: ProfileStatus;
}

export interface ProfileDefaultResult {
  readonly profile_id: string;
  readonly is_default: true;
}

export interface VariantAssignmentResult {
  readonly model_id: string;
  readonly family_id: string;
}

export interface ProfileTestQueuedResult {
  readonly job_id: string;
  readonly profile_id: string;
  readonly status: 'queued';
}

export interface ModelProfileBridgeError {
  readonly error: string;
}

export type ModelProfileBridgeResult<T> = T | ModelProfileBridgeError;

/** Profile hard limits for UI validation. */
export const PROFILE_LIMITS = {
  NAME_MAX: 100,
  DESC_MAX: 2000,
  CONTEXT_MIN: 256,
  CONTEXT_MAX: 131072,
  THREADS_MIN: 1,
  THREADS_MAX: 256,
  BATCH_MIN: 1,
  BATCH_MAX: 4096,
  GPU_LAYERS_MIN: 0,
  GPU_LAYERS_MAX: 1024,
  TIMEOUT_MIN: 10,
  TIMEOUT_MAX: 600,
} as const;
