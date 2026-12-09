/**
 * Model profile IPC validation — Step 34.
 * Validates all renderer inputs before forwarding to backend.
 * No arbitrary runtime arguments, paths, or executable names.
 */
import { PROFILE_LIMITS } from '../../shared/model-profile-contracts.js';
import type {
  ModelFamilyCreateRequest, ModelFamilyUpdateRequest, ModelVariantUpdateRequest,
  ProfileCreateRequest, ProfileUpdateRequest,
} from '../../shared/model-profile-contracts.js';

const VALID_COMPUTE_MODES = new Set(['cpu', 'automatic', 'accelerator-preferred']);

export function validateProfileCreate(value: unknown): ProfileCreateRequest | null {
  if (typeof value !== 'object' || value === null) return null;
  const v = value as Record<string, unknown>;
  if (!hasOnlyKeys(v, ['name', 'description', 'runtime_adapter_id', 'compute_mode',
    'context_size', 'cpu_threads', 'batch_size', 'gpu_offload_layers',
    'memory_map_enabled', 'memory_lock_enabled', 'execution_timeout_seconds'])) return null;
  if (typeof v.name !== 'string' || !v.name.trim() || v.name.length > PROFILE_LIMITS.NAME_MAX) return null;
  if (typeof v.runtime_adapter_id !== 'string' || !v.runtime_adapter_id) return null;
  if (typeof v.compute_mode !== 'string' || !VALID_COMPUTE_MODES.has(v.compute_mode)) return null;
  const ctx = Number(v.context_size);
  if (!Number.isInteger(ctx) || ctx < PROFILE_LIMITS.CONTEXT_MIN || ctx > PROFILE_LIMITS.CONTEXT_MAX) return null;
  const threads = Number(v.cpu_threads);
  if (!Number.isInteger(threads) || threads < PROFILE_LIMITS.THREADS_MIN || threads > PROFILE_LIMITS.THREADS_MAX) return null;
  const batch = Number(v.batch_size);
  if (!Number.isInteger(batch) || batch < PROFILE_LIMITS.BATCH_MIN || batch > PROFILE_LIMITS.BATCH_MAX) return null;
  const gpu = Number(v.gpu_offload_layers);
  if (!Number.isInteger(gpu) || gpu < PROFILE_LIMITS.GPU_LAYERS_MIN || gpu > PROFILE_LIMITS.GPU_LAYERS_MAX) return null;
  const timeout = Number(v.execution_timeout_seconds);
  if (!Number.isInteger(timeout) || timeout < PROFILE_LIMITS.TIMEOUT_MIN || timeout > PROFILE_LIMITS.TIMEOUT_MAX) return null;
  return {
    name: String(v.name).trim(),
    description: typeof v.description === 'string' ? v.description.slice(0, PROFILE_LIMITS.DESC_MAX) : null,
    runtime_adapter_id: String(v.runtime_adapter_id),
    compute_mode: v.compute_mode as 'cpu' | 'automatic' | 'accelerator-preferred',
    context_size: ctx, cpu_threads: threads, batch_size: batch,
    gpu_offload_layers: gpu, execution_timeout_seconds: timeout,
    memory_map_enabled: v.memory_map_enabled !== false,
    memory_lock_enabled: v.memory_lock_enabled === true,
  };
}

export function validateProfileUpdate(value: unknown): ProfileUpdateRequest | null {
  if (!isRecord(value)) return null;
  if (!hasOnlyKeys(value, ['name', 'description', 'compute_mode', 'context_size',
    'cpu_threads', 'batch_size', 'gpu_offload_layers', 'memory_map_enabled',
    'memory_lock_enabled', 'execution_timeout_seconds', 'expected_revision'])) return null;
  if (!isRevision(value.expected_revision)) return null;
  const result: Record<string, unknown> = { expected_revision: value.expected_revision };
  if ('name' in value) {
    if (typeof value.name !== 'string' || !value.name.trim() || value.name.length > PROFILE_LIMITS.NAME_MAX) return null;
    result.name = value.name.trim();
  }
  if ('description' in value) {
    if (value.description !== null && (typeof value.description !== 'string' || value.description.length > PROFILE_LIMITS.DESC_MAX)) return null;
    result.description = value.description;
  }
  if ('compute_mode' in value) {
    if (typeof value.compute_mode !== 'string' || !VALID_COMPUTE_MODES.has(value.compute_mode)) return null;
    result.compute_mode = value.compute_mode;
  }
  if (!copyBoundedInteger(value, result, 'context_size', PROFILE_LIMITS.CONTEXT_MIN, PROFILE_LIMITS.CONTEXT_MAX)) return null;
  if (!copyBoundedInteger(value, result, 'cpu_threads', PROFILE_LIMITS.THREADS_MIN, PROFILE_LIMITS.THREADS_MAX)) return null;
  if (!copyBoundedInteger(value, result, 'batch_size', PROFILE_LIMITS.BATCH_MIN, PROFILE_LIMITS.BATCH_MAX)) return null;
  if (!copyBoundedInteger(value, result, 'gpu_offload_layers', PROFILE_LIMITS.GPU_LAYERS_MIN, PROFILE_LIMITS.GPU_LAYERS_MAX)) return null;
  if (!copyBoundedInteger(value, result, 'execution_timeout_seconds', PROFILE_LIMITS.TIMEOUT_MIN, PROFILE_LIMITS.TIMEOUT_MAX)) return null;
  for (const key of ['memory_map_enabled', 'memory_lock_enabled'] as const) {
    if (key in value) {
      if (typeof value[key] !== 'boolean') return null;
      result[key] = value[key];
    }
  }
  return result as unknown as ProfileUpdateRequest;
}

export function validateVariantUpdate(value: unknown): ModelVariantUpdateRequest | null {
  if (!isRecord(value) || !hasOnlyKeys(value, ['quantization', 'family_id'])) return null;
  const result: { quantization?: string; family_id?: string | null } = {};
  if ('quantization' in value) {
    if (typeof value.quantization !== 'string' || !value.quantization.trim() || value.quantization.length > 64) return null;
    result.quantization = value.quantization.trim();
  }
  if ('family_id' in value) {
    if (value.family_id !== null && validateIdentifier(value.family_id) === null) return null;
    result.family_id = value.family_id as string | null;
  }
  return result;
}

export function validateFamilyCreate(value: unknown): ModelFamilyCreateRequest | null {
  if (!isRecord(value) || !hasOnlyKeys(value, ['project_id', 'name', 'description', 'architecture_hint'])) return null;
  const projectId = validateIdentifier(value.project_id);
  if (!projectId || typeof value.name !== 'string' || !value.name.trim() || value.name.length > PROFILE_LIMITS.NAME_MAX) return null;
  const description = validateOptionalText(value.description, PROFILE_LIMITS.DESC_MAX);
  const architecture = validateOptionalText(value.architecture_hint, 200);
  if (description === false || architecture === false) return null;
  return { project_id: projectId, name: value.name.trim(), description, architecture_hint: architecture };
}

export function validateFamilyUpdate(value: unknown): ModelFamilyUpdateRequest | null {
  if (!isRecord(value) || !hasOnlyKeys(value, ['name', 'description', 'architecture_hint'])) return null;
  const result: { name?: string; description?: string | null; architecture_hint?: string | null } = {};
  if ('name' in value) {
    if (typeof value.name !== 'string' || !value.name.trim() || value.name.length > PROFILE_LIMITS.NAME_MAX) return null;
    result.name = value.name.trim();
  }
  if ('description' in value) {
    const description = validateOptionalText(value.description, PROFILE_LIMITS.DESC_MAX);
    if (description === false) return null;
    result.description = description;
  }
  if ('architecture_hint' in value) {
    const architecture = validateOptionalText(value.architecture_hint, 200);
    if (architecture === false) return null;
    result.architecture_hint = architecture;
  }
  return result;
}

export function validateContextSize(value: unknown): number | null {
  return typeof value === 'number' && Number.isInteger(value) &&
    value >= PROFILE_LIMITS.CONTEXT_MIN && value <= PROFILE_LIMITS.CONTEXT_MAX ? value : null;
}

export function validateModelId(v: unknown): string | null {
  return validateIdentifier(v);
}

export function validateProfileId(v: unknown): string | null {
  return validateIdentifier(v);
}

export const validateFamilyId = validateProfileId;
export const validateProjectId = validateModelId;

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function hasOnlyKeys(value: Record<string, unknown>, allowed: readonly string[]): boolean {
  const allowedKeys = new Set(allowed);
  return Object.keys(value).every((key) => allowedKeys.has(key));
}

function validateIdentifier(value: unknown): string | null {
  return typeof value === 'string' && /^[A-Za-z0-9][A-Za-z0-9._:-]{0,199}$/.test(value) ? value : null;
}

function isRevision(value: unknown): value is number {
  return typeof value === 'number' && Number.isInteger(value) && value >= 0;
}

function copyBoundedInteger(source: Record<string, unknown>, target: Record<string, unknown>, key: string, minimum: number, maximum: number): boolean {
  if (!(key in source)) return true;
  const value = source[key];
  if (typeof value !== 'number' || !Number.isInteger(value) || value < minimum || value > maximum) return false;
  target[key] = value;
  return true;
}

function validateOptionalText(value: unknown, maximum: number): string | null | false {
  if (value === undefined || value === null) return null;
  return typeof value === 'string' && value.length <= maximum ? value : false;
}
