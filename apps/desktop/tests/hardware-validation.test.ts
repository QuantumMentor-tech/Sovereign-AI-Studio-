/**
 * Hardware validation tests — Step 31.
 */
import { describe, it, expect } from 'vitest';
import { validateHardwareResult } from '../src/main/hardware/hardware-validation.js';

const VALID_SNAPSHOT = {
  snapshot_revision: 1,
  detected_at: '2024-01-01T00:00:00+00:00',
  platform: 'linux',
  platform_version: null,
  cpu: { architecture: 'x86_64', logical_core_count: 8, physical_core_count: 4,
         vendor: null, model_name: null, instruction_set_hints: [], confidence: 'reported' },
  memory: { total_bytes: null, available_bytes: null, availability_confidence: 'unknown' },
  storage: { free_bytes: null, total_bytes: null, usage_percentage: null, confidence: 'unknown' },
  devices: [],
  runtime_hints: { cpu_execution_possible: true, accelerator_detected: false,
                   accelerator_runtime_verified: false, model_runtime_installed: false, local_inference_ready: false },
  resource_tier: 'unknown',
  warnings: [],
};

describe('validateHardwareResult', () => {
  it('accepts valid result', () => {
    const input = { snapshot: VALID_SNAPSHOT, from_cache: false, refresh_duration_ms: null };
    expect(validateHardwareResult(input)).not.toBeNull();
  });

  it('rejects null', () => {
    expect(validateHardwareResult(null)).toBeNull();
  });

  it('rejects missing snapshot', () => {
    expect(validateHardwareResult({ from_cache: false })).toBeNull();
  });

  it('rejects non-object', () => {
    expect(validateHardwareResult('string')).toBeNull();
    expect(validateHardwareResult(42)).toBeNull();
  });
});
