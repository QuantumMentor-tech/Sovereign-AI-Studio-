/**
 * Step 33 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { RuntimeIpcChannels } from '../src/shared/runtime-ipc-channels.js';

const ROOT = process.cwd();
const SHARED = path.join(ROOT, 'src', 'shared');
const MAIN_RT = path.join(ROOT, 'src', 'main', 'runtime');
const RENDERER_REG = path.join(ROOT, 'src', 'renderer', 'registry');

function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 33 desktop contract', () => {
  describe('New shared files', () => {
    it('runtime-contracts.ts', () => expect(exists(path.join(SHARED, 'runtime-contracts.ts'))).toBe(true));
    it('runtime-ipc-channels.ts', () => expect(exists(path.join(SHARED, 'runtime-ipc-channels.ts'))).toBe(true));
  });

  describe('New main runtime files', () => {
    for (const f of ['backend-runtime-client.ts', 'runtime-validation.ts', 'runtime-ipc.ts', 'index.ts']) {
      it(f, () => expect(exists(path.join(MAIN_RT, f))).toBe(true));
    }
  });

  describe('New renderer files', () => {
    it('runtime-panel.tsx', () => expect(exists(path.join(RENDERER_REG, 'runtime-panel.tsx'))).toBe(true));
  });

  describe('IPC channels', () => {
    it('has 7 runtime channels', () => {
      expect(Object.keys(RuntimeIpcChannels)).toHaveLength(7);
    });
  });

  describe('Preload runtime surface', () => {
    it('preload imports runtime-ipc-channels', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('runtime-ipc-channels');
    });
    it('preload has 7 runtime operations', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      const matches = src.match(/RuntimeIpcChannels\.\w+/g);
      expect(matches?.length).toBe(7);
    });
    it('preload exposes runtime.generateOnce', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('RuntimeIpcChannels.GENERATE_ONCE');
    });
  });

  describe('Backend client security', () => {
    it('uses node:http', () => {
      const src = read(path.join(MAIN_RT, 'backend-runtime-client.ts'));
      expect(src).toContain("from 'node:http'");
    });
    it('uses 127.0.0.1', () => {
      const src = read(path.join(MAIN_RT, 'backend-runtime-client.ts'));
      expect(src).toContain('127.0.0.1');
    });
    it('has response size limit', () => {
      const src = read(path.join(MAIN_RT, 'backend-runtime-client.ts'));
      expect(src).toContain('MAX_RESPONSE_BYTES');
    });
  });

  describe('Runtime validation', () => {
    it('has MAX_PROMPT_CHARS limit', () => {
      const src = read(path.join(MAIN_RT, 'runtime-validation.ts'));
      expect(src).toContain('MAX_PROMPT_CHARS');
    });
    it('has fixed smoke test prompt', () => {
      const src = read(path.join(MAIN_RT, 'runtime-validation.ts'));
      expect(src).toContain('FIXED_SMOKE_TEST_PROMPT');
      expect(src).toContain('READY');
    });
    it('no executable path accepted', () => {
      const src = read(path.join(MAIN_RT, 'runtime-validation.ts'));
      expect(src).not.toContain('executable_path');
      expect(src).not.toContain('commandFlag');
    });
  });

  describe('Runtime panel security', () => {
    it('no general prompt editor in panel', () => {
      const src = read(path.join(RENDERER_REG, 'runtime-panel.tsx'));
      expect(src).not.toContain('<textarea');
      expect(src).not.toContain('<input type="text"');
    });
    it('smoke test uses fixed prompt', () => {
      const src = read(path.join(RENDERER_REG, 'runtime-panel.tsx'));
      expect(src).toContain('SMOKE_TEST_PROMPT');
      expect(src).not.toContain('window.confirm(');
    });
    it('no executable path rendered', () => {
      const src = read(path.join(RENDERER_REG, 'runtime-panel.tsx'));
      expect(src).not.toContain('.executable_path');
    });
  });

  describe('Phase 5+6 files intact', () => {
    it('hardware-contracts.ts', () => expect(exists(path.join(SHARED, 'hardware-contracts.ts'))).toBe(true));
    it('model-discovery-contracts.ts', () => expect(exists(path.join(SHARED, 'model-discovery-contracts.ts'))).toBe(true));
  });
});
