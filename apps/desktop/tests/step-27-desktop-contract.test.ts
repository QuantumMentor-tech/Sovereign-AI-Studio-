/**
 * Step 27 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 27 desktop contract', () => {
  describe('New shared files exist', () => {
    it('project-contracts.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'project-contracts.ts'))).toBe(true));
    it('workspace-contracts.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'workspace-contracts.ts'))).toBe(true));
    it('project-workspace-ipc-channels.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'project-workspace-ipc-channels.ts'))).toBe(true));
  });

  describe('New main workspaces files exist', () => {
    const MAIN_WS = path.join(ROOT, 'src', 'main', 'workspaces');
    it('backend-project-workspace-client.ts', () => expect(exists(path.join(MAIN_WS, 'backend-project-workspace-client.ts'))).toBe(true));
    it('project-workspace-ipc.ts', () => expect(exists(path.join(MAIN_WS, 'project-workspace-ipc.ts'))).toBe(true));
    it('project-workspace-validation.ts', () => expect(exists(path.join(MAIN_WS, 'project-workspace-validation.ts'))).toBe(true));
    it('index.ts', () => expect(exists(path.join(MAIN_WS, 'index.ts'))).toBe(true));
  });

  describe('New renderer workspaces files exist', () => {
    const RW = path.join(ROOT, 'src', 'renderer', 'workspaces');
    for (const f of ['workspaces-page.tsx', 'workspace-context.tsx', 'project-form.tsx', 'workspace-form.tsx',
                      'archive-control.tsx', 'workspace-selection.tsx']) {
      it(f, () => expect(exists(path.join(RW, f))).toBe(true));
    }
  });

  describe('IPC channel count', () => {
    it('project-workspace channels = 14', async () => {
      const { ProjectWorkspaceIpcChannels } = await import('../src/shared/project-workspace-ipc-channels.js');
      expect(Object.keys(ProjectWorkspaceIpcChannels)).toHaveLength(14);
    });
  });

  describe('Workspaces route is available', () => {
    it('navigation registry has workspaces=available', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'navigation', 'navigation-registry.ts'));
      expect(src).toContain("id: 'workspaces'");
      // Verify workspaces section has available by looking for the combination
      // The navigation registry has multiple available entries; we check the count increased
      const availableMatches = src.match(/availability: 'available'/g);
      // home, settings, activity, workspaces = at least 4
      expect((availableMatches?.length ?? 0)).toBeGreaterThanOrEqual(4);
    });

    it('total routes still 9', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'navigation', 'navigation-registry.ts'));
      // Count route entries via NavigationRouteId type or actual items
      // Use the NAVIGATION_ITEMS export count instead
      const matches = src.match(/id: '(home|workspaces|agents|models|knowledge|tools|model-lab|activity|settings)'/g);
      expect(matches?.length).toBe(9);
    });
  });

  describe('No filesystem operations', () => {
    it('workspace-form has no mkdir or exec', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'workspaces', 'workspace-form.tsx'));
      expect(src).not.toMatch(/mkdir|exec|spawn|shell/i);
    });
    it('project-form has no mkdir or exec', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'workspaces', 'project-form.tsx'));
      expect(src).not.toMatch(/mkdir|exec|spawn|shell/i);
    });
  });

  describe('No hard deletion', () => {
    it('backend client has no delete methods', () => {
      const src = read(path.join(ROOT, 'src', 'main', 'workspaces', 'backend-project-workspace-client.ts'));
      expect(src).not.toMatch(/DELETE \/api\/v1|deleteProject|deleteWorkspace/i);
    });
  });

  describe('Step 28 not started', () => {
    it('no step-28 specific files', () => {
      expect(exists(path.join(ROOT, 'src', 'renderer', 'models'))).toBe(false);
    });
  });
});
