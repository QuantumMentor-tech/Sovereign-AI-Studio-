/**
 * Step 31 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { HardwareIpcChannels } from '../src/shared/hardware-ipc-channels.js';

const ROOT = process.cwd();
const SHARED = path.join(ROOT, 'src', 'shared');
const MAIN_HW = path.join(ROOT, 'src', 'main', 'hardware');
const RENDERER_HW = path.join(ROOT, 'src', 'renderer', 'hardware');

function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 31 desktop contract', () => {
  describe('New shared files', () => {
    it('hardware-contracts.ts exists', () => expect(exists(path.join(SHARED, 'hardware-contracts.ts'))).toBe(true));
    it('hardware-ipc-channels.ts exists', () => expect(exists(path.join(SHARED, 'hardware-ipc-channels.ts'))).toBe(true));
  });

  describe('New main hardware files', () => {
    for (const f of ['backend-hardware-client.ts', 'hardware-ipc.ts', 'hardware-validation.ts', 'index.ts']) {
      it(f, () => expect(exists(path.join(MAIN_HW, f))).toBe(true));
    }
  });

  describe('New renderer hardware files', () => {
    it('hardware-panel.tsx exists', () => {
      expect(exists(path.join(RENDERER_HW, 'hardware-panel.tsx'))).toBe(true);
    });
  });

  describe('IPC channels', () => {
    it('has exactly 2 hardware channels', () => {
      expect(Object.keys(HardwareIpcChannels)).toHaveLength(2);
    });
    it('GET channel is hardware:get', () => {
      expect(HardwareIpcChannels.GET).toBe('hardware:get');
    });
    it('REFRESH channel is hardware:refresh', () => {
      expect(HardwareIpcChannels.REFRESH).toBe('hardware:refresh');
    });
  });

  describe('Preload hardware surface', () => {
    it('preload imports hardware-ipc-channels', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('hardware-ipc-channels');
    });

    it('preload exposes hardware.get', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('HardwareIpcChannels.GET');
    });

    it('preload exposes hardware.refresh', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('HardwareIpcChannels.REFRESH');
    });
  });

  describe('Hardware panel does not expose forbidden info', () => {
    it('no .hostname data access in panel', () => {
      const src = read(path.join(RENDERER_HW, 'hardware-panel.tsx'));
      expect(src).not.toContain('.hostname');
      expect(src).not.toContain('.username');
    });
    it('no .serial data access in panel', () => {
      const src = read(path.join(RENDERER_HW, 'hardware-panel.tsx'));
      expect(src).not.toContain('.serial');
      expect(src).not.toContain('.mac_address');
    });
    it('no Install Driver button', () => {
      const src = read(path.join(RENDERER_HW, 'hardware-panel.tsx'));
      expect(src.toLowerCase()).not.toContain('install driver');
    });
  });

  describe('Phase 5 files still intact', () => {
    it('backup-recovery-contracts.ts exists', () => {
      expect(exists(path.join(SHARED, 'backup-recovery-contracts.ts'))).toBe(true);
    });
    it('registry-contracts.ts exists', () => {
      expect(exists(path.join(SHARED, 'registry-contracts.ts'))).toBe(true);
    });
  });

  describe('Backend client security', () => {
    it('uses node:http', () => {
      const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
      expect(src).toContain("from 'node:http'");
    });
    it('uses 127.0.0.1', () => {
      const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
      expect(src).toContain('127.0.0.1');
    });
    it('has response size limit', () => {
      const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
      expect(src).toContain('MAX_RESPONSE_BYTES');
    });
  });
});
