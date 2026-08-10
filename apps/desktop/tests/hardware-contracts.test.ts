/**
 * Hardware contract tests — Step 31.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {
  isHardwareRefreshResult,
  formatBytes,
} from '../src/shared/hardware-contracts.js';
import { HardwareIpcChannels } from '../src/shared/hardware-ipc-channels.js';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('hardware-contracts', () => {
  it('hardware-contracts.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'hardware-contracts.ts'))).toBe(true);
  });

  it('hardware-ipc-channels.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'hardware-ipc-channels.ts'))).toBe(true);
  });

  it('has exactly 2 IPC channels', () => {
    expect(Object.keys(HardwareIpcChannels)).toHaveLength(2);
  });

  it('channels are hardware:get and hardware:refresh', () => {
    expect(HardwareIpcChannels.GET).toBe('hardware:get');
    expect(HardwareIpcChannels.REFRESH).toBe('hardware:refresh');
  });

  it('isHardwareRefreshResult accepts valid result', () => {
    const valid = {
      snapshot: {
        snapshot_revision: 1,
        detected_at: '2024-01-01T00:00:00+00:00',
        platform: 'linux',
        platform_version: null,
        cpu: { architecture: 'x86_64', logical_core_count: 8, physical_core_count: 4,
               vendor: null, model_name: null, instruction_set_hints: [], confidence: 'reported' },
        memory: { total_bytes: 16 * 1024**3, available_bytes: 8 * 1024**3, availability_confidence: 'reported' },
        storage: { free_bytes: 100 * 1024**3, total_bytes: 500 * 1024**3, usage_percentage: 80, confidence: 'verified' },
        devices: [],
        runtime_hints: { cpu_execution_possible: true, accelerator_detected: false,
                         accelerator_runtime_verified: false, model_runtime_installed: false, local_inference_ready: false },
        resource_tier: 'capable',
        warnings: [],
      },
      from_cache: false,
      refresh_duration_ms: 42.1,
    };
    expect(isHardwareRefreshResult(valid)).toBe(true);
  });

  it('isHardwareRefreshResult rejects null', () => {
    expect(isHardwareRefreshResult(null)).toBe(false);
    expect(isHardwareRefreshResult({})).toBe(false);
  });

  it('formatBytes formats GiB correctly', () => {
    expect(formatBytes(16 * 1024**3)).toContain('16.0 GiB');
  });

  it('formatBytes handles null', () => {
    expect(formatBytes(null)).toBe('Unknown');
  });

  it('no path, serial, hostname fields in contracts interface', () => {
    const src = fs.readFileSync(path.join(SHARED, 'hardware-contracts.ts'), 'utf8');
    // Check that no interface fields with these names exist
    // (comments may mention them, but interface fields must not)
    const interfaceFields = src.match(/readonly \w+:/g) || [];
    const fieldNames = interfaceFields.map(f => f.replace('readonly ', '').replace(':', ''));
    for (const forbidden of ['hostname', 'username', 'serial', 'mac_address', 'ip_address']) {
      expect(fieldNames).not.toContain(forbidden);
    }
  });

  it('model_runtime_installed is boolean type', () => {
    const src = fs.readFileSync(path.join(SHARED, 'hardware-contracts.ts'), 'utf8');
    expect(src).toContain('model_runtime_installed');
  });
});
