/** Model profile IPC validation — Step 34. */
import { describe, expect, it } from 'vitest';
import {
  validateContextSize, validateFamilyCreate, validateProfileCreate,
  validateProfileUpdate, validateVariantUpdate,
} from '../src/main/model-profiles/model-profile-validation.js';

const validCreate = {
  name: 'Balanced',
  runtime_adapter_id: 'llama-cpp',
  compute_mode: 'automatic',
  context_size: 4096,
  cpu_threads: 8,
  batch_size: 512,
  gpu_offload_layers: 0,
  memory_map_enabled: true,
  memory_lock_enabled: false,
  execution_timeout_seconds: 120,
};

describe('model profile validation', () => {
  it('accepts an allowlisted create request', () => {
    expect(validateProfileCreate(validCreate)?.name).toBe('Balanced');
  });

  it('rejects arbitrary runtime fields on create', () => {
    expect(validateProfileCreate({ ...validCreate, executable_path: 'hidden' })).toBeNull();
    expect(validateProfileCreate({ ...validCreate, args: ['--unsafe'] })).toBeNull();
  });

  it('copies only validated update fields', () => {
    expect(validateProfileUpdate({ context_size: 8192, expected_revision: 2 })).toEqual({
      context_size: 8192,
      expected_revision: 2,
    });
  });

  it('rejects unknown and out-of-range update fields', () => {
    expect(validateProfileUpdate({ prompt: 'secret', expected_revision: 1 })).toBeNull();
    expect(validateProfileUpdate({ context_size: 1, expected_revision: 1 })).toBeNull();
  });

  it('validates variant and family payloads without paths', () => {
    expect(validateVariantUpdate({ quantization: 'Q4_K_M', family_id: null })).toEqual({
      quantization: 'Q4_K_M', family_id: null,
    });
    expect(validateVariantUpdate({ quantization: 'Q4_K_M', source_path: 'hidden' })).toBeNull();
    expect(validateFamilyCreate({ project_id: 'project-1', name: 'Llama' })?.name).toBe('Llama');
  });

  it('bounds memory-estimate context sizes', () => {
    expect(validateContextSize(256)).toBe(256);
    expect(validateContextSize(131072)).toBe(131072);
    expect(validateContextSize(131073)).toBeNull();
  });
});