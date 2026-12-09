/**
 * Step 34 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { ModelProfileIpcChannels } from '../src/shared/model-profile-ipc-channels.js';

const ROOT = process.cwd();
const SHARED = path.join(ROOT, 'src', 'shared');
const MAIN_MP = path.join(ROOT, 'src', 'main', 'model-profiles');

function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 34 desktop contract', () => {
  describe('New shared files', () => {
    it('model-profile-contracts.ts', () => expect(exists(path.join(SHARED, 'model-profile-contracts.ts'))).toBe(true));
    it('model-profile-ipc-channels.ts', () => expect(exists(path.join(SHARED, 'model-profile-ipc-channels.ts'))).toBe(true));
  });

  describe('New main model-profiles files', () => {
    for (const f of ['backend-model-profile-client.ts', 'model-profile-validation.ts',
                     'model-profile-ipc.ts', 'index.ts']) {
      it(f, () => expect(exists(path.join(MAIN_MP, f))).toBe(true));
    }
  });

  describe('IPC channels', () => {
    it('has 19 profile channels', () => {
      expect(Object.keys(ModelProfileIpcChannels)).toHaveLength(19);
    });
  });

  describe('Main-process registration', () => {
    it('registers discovery, runtime, and profile IPC', () => {
      const src = read(path.join(ROOT, 'src', 'main', 'main.ts'));
      expect(src).toContain('registerModelDiscoveryIpc(');
      expect(src).toContain('registerRuntimeIpc(');
      expect(src).toContain('registerModelProfileIpc(');
    });
  });

  describe('Preload profile surface', () => {
    it('preload imports model-profile-ipc-channels', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('model-profile-ipc-channels');
    });
    it('preload has 19 profile operations', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      const matches = src.match(/ModelProfileIpcChannels\.\w+/g);
      expect(matches?.length).toBe(19);
    });
    it('preload exposes modelProfiles.test', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('ModelProfileIpcChannels.TEST');
    });
  });

  describe('Backend client security', () => {
    it('uses node:http', () => {
      const src = read(path.join(MAIN_MP, 'backend-model-profile-client.ts'));
      expect(src).toContain("from 'node:http'");
    });
    it('uses 127.0.0.1', () => {
      const src = read(path.join(MAIN_MP, 'backend-model-profile-client.ts'));
      expect(src).toContain('127.0.0.1');
    });
    it('has response size limit', () => {
      const src = read(path.join(MAIN_MP, 'backend-model-profile-client.ts'));
      expect(src).toContain('MAX_RESPONSE_BYTES');
    });
  });

  describe('Profile validation', () => {
    it('has PROFILE_LIMITS enforcement', () => {
      const src = read(path.join(MAIN_MP, 'model-profile-validation.ts'));
      expect(src).toContain('PROFILE_LIMITS');
    });
    it('no executable_path field accepted', () => {
      const src = read(path.join(MAIN_MP, 'model-profile-validation.ts'));
      expect(src).not.toContain('executable_path');
      expect(src).not.toContain('commandFlag');
    });
  });

  describe('Phase 5-6 files intact', () => {
    it('runtime-contracts.ts', () => expect(exists(path.join(SHARED, 'runtime-contracts.ts'))).toBe(true));
    it('hardware-contracts.ts', () => expect(exists(path.join(SHARED, 'hardware-contracts.ts'))).toBe(true));
  });
});
