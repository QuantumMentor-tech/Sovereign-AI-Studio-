/**
 * Runtime contract tests — Step 33.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {
  isGenerateOnceResult,
  isRuntimeStatus,
} from '../src/shared/runtime-contracts.js';
import { RuntimeIpcChannels } from '../src/shared/runtime-ipc-channels.js';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('runtime-contracts', () => {
  it('runtime-contracts.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'runtime-contracts.ts'))).toBe(true);
  });

  it('runtime-ipc-channels.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'runtime-ipc-channels.ts'))).toBe(true);
  });

  it('has 7 IPC channels', () => {
    expect(Object.keys(RuntimeIpcChannels)).toHaveLength(7);
  });

  it('all channel values unique', () => {
    const values = Object.values(RuntimeIpcChannels);
    expect(new Set(values).size).toBe(values.length);
  });

  it('LIST_ADAPTERS channel', () => {
    expect(RuntimeIpcChannels.LIST_ADAPTERS).toBe('runtime:list-adapters');
  });

  it('GENERATE_ONCE channel', () => {
    expect(RuntimeIpcChannels.GENERATE_ONCE).toBe('runtime:generate-once');
  });

  it('isGenerateOnceResult accepts valid result', () => {
    const result = {
      job_id: 'j1', model_id: 'm1', adapter_id: 'llama-cpp',
      text: 'READY', finish_reason: 'completed',
      generated_token_count: 1, duration_ms: 100, runtime_warnings: [],
    };
    expect(isGenerateOnceResult(result)).toBe(true);
  });

  it('isGenerateOnceResult rejects no text', () => {
    expect(isGenerateOnceResult({ job_id: 'j1', model_id: 'm1', adapter_id: 'x' })).toBe(false);
  });

  it('isRuntimeStatus accepts valid status', () => {
    const s = { state: 'available', active_model_id: null, active_adapter_id: null,
                active_job_id: null, available_adapters: ['llama-cpp'], warnings: [] };
    expect(isRuntimeStatus(s)).toBe(true);
  });

  it('GenerateOnceResult interface has no prompt field', () => {
    const src = fs.readFileSync(path.join(SHARED, 'runtime-contracts.ts'), 'utf8');
    const resultBlock = src.match(/GenerateOnceResult \{[\s\S]*?\}/)?.[0] || '';
    const fields = (resultBlock.match(/readonly (\w+)/g) || []).map(f => f.replace('readonly ', ''));
    expect(fields).not.toContain('prompt');
    expect(fields).not.toContain('input_prompt');
  });

  it('AdapterInfo interface has no executable_path field', () => {
    const src = fs.readFileSync(path.join(SHARED, 'runtime-contracts.ts'), 'utf8');
    const adapterBlock = src.match(/AdapterInfo \{[\s\S]*?\}/)?.[0] || '';
    const fields = (adapterBlock.match(/readonly (\w+)/g) || []).map(f => f.replace('readonly ', ''));
    expect(fields).not.toContain('executable_path');
    expect(fields).not.toContain('command');
  });
});
