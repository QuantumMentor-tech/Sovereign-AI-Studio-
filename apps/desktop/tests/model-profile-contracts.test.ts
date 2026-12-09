/**
 * Model profile contract tests — Step 34.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { PROFILE_LIMITS } from '../src/shared/model-profile-contracts.js';
import { ModelProfileIpcChannels } from '../src/shared/model-profile-ipc-channels.js';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('model-profile-contracts', () => {
  it('model-profile-contracts.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'model-profile-contracts.ts'))).toBe(true);
  });

  it('model-profile-ipc-channels.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'model-profile-ipc-channels.ts'))).toBe(true);
  });

  it('has 19 IPC channels', () => {
    expect(Object.keys(ModelProfileIpcChannels)).toHaveLength(19);
  });

  it('all channel values unique', () => {
    const values = Object.values(ModelProfileIpcChannels);
    expect(new Set(values).size).toBe(values.length);
  });

  it('LIST channel exists', () => {
    expect(ModelProfileIpcChannels.LIST).toBe('model-profiles:list');
  });

  it('TEST channel exists', () => {
    expect(ModelProfileIpcChannels.TEST).toBe('model-profiles:test');
  });

  it('PROFILE_LIMITS are correct', () => {
    expect(PROFILE_LIMITS.NAME_MAX).toBe(100);
    expect(PROFILE_LIMITS.CONTEXT_MIN).toBe(256);
    expect(PROFILE_LIMITS.CONTEXT_MAX).toBe(131072);
    expect(PROFILE_LIMITS.TIMEOUT_MIN).toBe(10);
    expect(PROFILE_LIMITS.TIMEOUT_MAX).toBe(600);
  });

  it('ModelProfile interface has no prompt field', () => {
    const src = fs.readFileSync(path.join(SHARED, 'model-profile-contracts.ts'), 'utf8');
    const profileBlock = src.match(/ModelProfile \{[\s\S]*?\}/)?.[0] || '';
    const fields = (profileBlock.match(/readonly (\w+)/g) || []).map(f => f.replace('readonly ', ''));
    expect(fields).not.toContain('prompt');
    expect(fields).not.toContain('system_prompt');
  });

  it('ProfileCreateRequest has no executable_path', () => {
    const src = fs.readFileSync(path.join(SHARED, 'model-profile-contracts.ts'), 'utf8');
    const createBlock = src.match(/ProfileCreateRequest \{[\s\S]*?\}/)?.[0] || '';
    const fields = (createBlock.match(/readonly (\w+)/g) || []).map(f => f.replace('readonly ', ''));
    expect(fields).not.toContain('executable_path');
    expect(fields).not.toContain('command');
    expect(fields).not.toContain('env');
  });
});
