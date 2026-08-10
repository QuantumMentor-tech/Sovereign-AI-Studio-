/**
 * Model discovery contract tests — Step 32.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {
  isDiscoverySourceToken,
} from '../src/shared/model-discovery-contracts.js';
import { ModelDiscoveryIpcChannels } from '../src/shared/model-discovery-ipc-channels.js';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('model-discovery-contracts', () => {
  it('model-discovery-contracts.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'model-discovery-contracts.ts'))).toBe(true);
  });

  it('model-discovery-ipc-channels.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'model-discovery-ipc-channels.ts'))).toBe(true);
  });

  it('has 9 IPC channels', () => {
    expect(Object.keys(ModelDiscoveryIpcChannels)).toHaveLength(9);
  });

  it('all channel values are unique', () => {
    const values = Object.values(ModelDiscoveryIpcChannels);
    expect(new Set(values).size).toBe(values.length);
  });

  it('SELECT_SOURCE channel exists', () => {
    expect(ModelDiscoveryIpcChannels.SELECT_SOURCE).toBe('models:discovery-select-source');
  });

  it('isDiscoverySourceToken accepts valid token', () => {
    const token = {
      selection_token: 'abc-uuid-123',
      safe_name: 'MyModels',
      source_kind: 'directory' as const,
      expires_at: new Date().toISOString(),
    };
    expect(isDiscoverySourceToken(token)).toBe(true);
  });

  it('isDiscoverySourceToken rejects cancelled', () => {
    expect(isDiscoverySourceToken({ cancelled: true })).toBe(false);
  });

  it('isDiscoverySourceToken rejects missing fields', () => {
    expect(isDiscoverySourceToken({ selection_token: 'x' })).toBe(false);
  });

  it('no path fields in DiscoveryRunSummary interface', () => {
    const src = fs.readFileSync(path.join(SHARED, 'model-discovery-contracts.ts'), 'utf8');
    const interfaceBlock = src.match(/DiscoveryRunSummary \{[\s\S]*?\}/)?.[0] || '';
    const fields = (interfaceBlock.match(/readonly (\w+)/g) || []).map(f => f.replace('readonly ', ''));
    for (const bad of ['source_path', 'source_root', 'private_path', 'absolute_path']) {
      expect(fields).not.toContain(bad);
    }
  });

  it('no path fields in DiscoveryCandidateSummary interface', () => {
    const src = fs.readFileSync(path.join(SHARED, 'model-discovery-contracts.ts'), 'utf8');
    const candidateBlock = src.match(/DiscoveryCandidateSummary \{[\s\S]*?\}/)?.[0] || '';
    const fields = (candidateBlock.match(/readonly (\w+)/g) || []).map(f => f.replace('readonly ', ''));
    for (const bad of ['source_path_private', 'absolute_path', 'full_path']) {
      expect(fields).not.toContain(bad);
    }
  });
});
