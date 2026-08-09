/**
 * Step 28 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 28 desktop contract', () => {
  describe('New shared files exist', () => {
    it('registry-contracts.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'registry-contracts.ts'))).toBe(true));
    it('registry-ipc-channels.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'registry-ipc-channels.ts'))).toBe(true));
  });

  describe('New main registry files exist', () => {
    const MAIN_REG = path.join(ROOT, 'src', 'main', 'registry');
    for (const f of ['source-selection-token-store.ts', 'source-selection-service.ts', 'backend-registry-client.ts', 'registry-ipc.ts', 'index.ts']) {
      it(f, () => expect(exists(path.join(MAIN_REG, f))).toBe(true));
    }
  });

  describe('New renderer registry files exist', () => {
    const RR = path.join(ROOT, 'src', 'renderer', 'registry');
    for (const f of ['registry-page.tsx', 'registry-context.tsx', 'registry-tabs.tsx', 'registry-list.tsx', 'registry-detail.tsx', 'registry-form.tsx', 'source-selector.tsx', 'availability-badge.tsx']) {
      it(f, () => expect(exists(path.join(RR, f))).toBe(true));
    }
  });

  describe('Models route is available', () => {
    it('navigation registry has models=available', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'navigation', 'navigation-registry.ts'));
      const modelIdx = src.indexOf("id: 'models'");
      const snippet = src.slice(modelIdx, modelIdx + 300);
      expect(snippet).toContain("availability: 'available'");
    });

    it('total routes still 9', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'navigation', 'navigation-registry.ts'));
      const matches = src.match(/id: '(home|workspaces|agents|models|knowledge|tools|model-lab|activity|settings)'/g);
      expect(matches?.length).toBe(9);
    });

    it('available routes now include models', async () => {
      const { NAVIGATION_ITEMS } = await import('../src/renderer/navigation/navigation-registry.js');
      const available = NAVIGATION_ITEMS.filter(i => i.availability === 'available');
      expect(available.map(i => i.id)).toContain('models');
    });
  });

  describe('Registry IPC', () => {
    it('has 7 channels', async () => {
      const { RegistryIpcChannels } = await import('../src/shared/registry-ipc-channels.js');
      expect(Object.keys(RegistryIpcChannels)).toHaveLength(7);
    });
  });

  describe('No model loading or file execution', () => {
    it('registry-page.tsx has no torch or onnxruntime', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'registry', 'registry-page.tsx'));
      expect(src).not.toMatch(/torch|onnxruntime|transformers|llama_cpp/i);
    });
    it('source-selection-service.ts does not read file contents', () => {
      const src = read(path.join(ROOT, 'src', 'main', 'registry', 'source-selection-service.ts'));
      expect(src).not.toMatch(/readFile|readFileSync|createReadStream/i);
    });
  });

  describe('Step 29 not started', () => {
    it('no step-29 specific directories', () => {
      expect(exists(path.join(ROOT, 'src', 'renderer', 'agents'))).toBe(false);
      expect(exists(path.join(ROOT, 'src', 'renderer', 'tools'))).toBe(false);
    });
  });
});
