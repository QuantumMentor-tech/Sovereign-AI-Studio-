/**
 * Step 32 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { ModelDiscoveryIpcChannels } from '../src/shared/model-discovery-ipc-channels.js';

const ROOT = process.cwd();
const SHARED = path.join(ROOT, 'src', 'shared');
const MAIN_DISC = path.join(ROOT, 'src', 'main', 'model-discovery');
const RENDERER_REG = path.join(ROOT, 'src', 'renderer', 'registry');

function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 32 desktop contract', () => {
  describe('New shared files', () => {
    it('model-discovery-contracts.ts exists', () => expect(exists(path.join(SHARED, 'model-discovery-contracts.ts'))).toBe(true));
    it('model-discovery-ipc-channels.ts exists', () => expect(exists(path.join(SHARED, 'model-discovery-ipc-channels.ts'))).toBe(true));
  });

  describe('New main model-discovery files', () => {
    for (const f of ['backend-model-discovery-client.ts', 'model-discovery-ipc.ts', 'index.ts']) {
      it(f, () => expect(exists(path.join(MAIN_DISC, f))).toBe(true));
    }
  });

  describe('New renderer discovery files', () => {
    it('discovery-panel.tsx exists', () => expect(exists(path.join(RENDERER_REG, 'discovery-panel.tsx'))).toBe(true));
  });

  describe('IPC channels', () => {
    it('has exactly 9 discovery channels', () => {
      expect(Object.keys(ModelDiscoveryIpcChannels)).toHaveLength(9);
    });
    it('all channel values unique', () => {
      const values = Object.values(ModelDiscoveryIpcChannels);
      expect(new Set(values).size).toBe(values.length);
    });
  });

  describe('Preload discovery surface', () => {
    it('preload imports model-discovery-ipc-channels', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('model-discovery-ipc-channels');
    });
    it('preload exposes models.discovery.selectSource', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('ModelDiscoveryIpcChannels.SELECT_SOURCE');
    });
    it('preload has 9 discovery operations', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      const matches = src.match(/ModelDiscoveryIpcChannels\.\w+/g);
      expect(matches?.length).toBe(9);
    });
  });

  describe('Backend client security', () => {
    it('uses node:http', () => {
      const src = read(path.join(MAIN_DISC, 'backend-model-discovery-client.ts'));
      expect(src).toContain("from 'node:http'");
    });
    it('uses 127.0.0.1', () => {
      const src = read(path.join(MAIN_DISC, 'backend-model-discovery-client.ts'));
      expect(src).toContain('127.0.0.1');
    });
    it('has response size limit', () => {
      const src = read(path.join(MAIN_DISC, 'backend-model-discovery-client.ts'));
      expect(src).toContain('MAX_RESPONSE_BYTES');
    });
  });

  describe('Discovery panel security', () => {
    it('panel does not display paths', () => {
      const src = read(path.join(RENDERER_REG, 'discovery-panel.tsx'));
      expect(src).not.toContain('.source_path');
      expect(src).not.toContain('.absolute_path');
    });
    it('panel does not use window.confirm', () => {
      const src = read(path.join(RENDERER_REG, 'discovery-panel.tsx'));
      expect(src).not.toContain('window.confirm(');
    });
  });

  describe('Phase 5 and 6 files intact', () => {
    it('backup-recovery-contracts.ts exists', () => expect(exists(path.join(SHARED, 'backup-recovery-contracts.ts'))).toBe(true));
    it('hardware-contracts.ts exists', () => expect(exists(path.join(SHARED, 'hardware-contracts.ts'))).toBe(true));
  });
});
