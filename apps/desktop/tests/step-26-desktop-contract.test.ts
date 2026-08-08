/**
 * Step 26 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 26 desktop contract', () => {
  describe('New shared files exist', () => {
    it('profile-contracts.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'profile-contracts.ts'))).toBe(true));
    it('preferences-contracts.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'preferences-contracts.ts'))).toBe(true));
    it('profile-ipc-channels.ts', () => expect(exists(path.join(ROOT, 'src', 'shared', 'profile-ipc-channels.ts'))).toBe(true));
  });

  describe('New main profile files exist', () => {
    const MAIN_PROFILE = path.join(ROOT, 'src', 'main', 'profile');
    it('backend-profile-client.ts', () => expect(exists(path.join(MAIN_PROFILE, 'backend-profile-client.ts'))).toBe(true));
    it('profile-ipc.ts', () => expect(exists(path.join(MAIN_PROFILE, 'profile-ipc.ts'))).toBe(true));
    it('profile-payload-validation.ts', () => expect(exists(path.join(MAIN_PROFILE, 'profile-payload-validation.ts'))).toBe(true));
    it('index.ts', () => expect(exists(path.join(MAIN_PROFILE, 'index.ts'))).toBe(true));
  });

  describe('New renderer files exist', () => {
    it('renderer/profile/profile-context.tsx', () => expect(exists(path.join(ROOT, 'src', 'renderer', 'profile', 'profile-context.tsx'))).toBe(true));
    it('renderer/profile/profile-form.tsx', () => expect(exists(path.join(ROOT, 'src', 'renderer', 'profile', 'profile-form.tsx'))).toBe(true));
    it('renderer/preferences/preferences-context.tsx', () => expect(exists(path.join(ROOT, 'src', 'renderer', 'preferences', 'preferences-context.tsx'))).toBe(true));
    it('renderer/preferences/preferences-form.tsx', () => expect(exists(path.join(ROOT, 'src', 'renderer', 'preferences', 'preferences-form.tsx'))).toBe(true));
  });

  describe('IPC channel counts', () => {
    it('profile IPC channels = 4', async () => {
      const { ProfileIpcChannels } = await import('../src/shared/profile-ipc-channels.js');
      expect(Object.keys(ProfileIpcChannels)).toHaveLength(4);
    });
    it('total invokable IPC = 13 (task:6 + health:3 + profile:4)', async () => {
      const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
      const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
      const { ProfileIpcChannels } = await import('../src/shared/profile-ipc-channels.js');
      const total = Object.keys(TaskIpcChannels).length +
                    Object.keys(HealthIpcChannels).length +
                    Object.keys(ProfileIpcChannels).length;
      expect(total).toBe(13);
    });
  });

  describe('Preload has profile and preferences', () => {
    it('preload.ts exports profile bridge', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('profile:');
      expect(src).toContain('preferences:');
    });
  });

  describe('No browser storage', () => {
    it('profile-context has no localStorage', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'profile', 'profile-context.tsx'));
      expect(src).not.toMatch(/localStorage|sessionStorage/);
    });
    it('preferences-context has no localStorage', () => {
      const src = read(path.join(ROOT, 'src', 'renderer', 'preferences', 'preferences-context.tsx'));
      expect(src).not.toMatch(/localStorage|sessionStorage/);
    });
  });

  describe('No new dependencies', () => {
    it('package.json has no new profile-related packages', () => {
      const pkg = JSON.parse(read(path.join(ROOT, 'package.json')));
      const deps = { ...pkg.dependencies, ...pkg.devDependencies };
      for (const bad of ['zoneinfo', 'tzdata', 'moment', 'date-fns-tz']) {
        expect(deps[bad]).toBeUndefined();
      }
    });
  });

  describe('Step 27 not started', () => {
    it('no Step 27 files exist', () => {
      expect(exists(path.join(ROOT, 'src', 'renderer', 'workspace'))).toBe(false);
      expect(exists(path.join(ROOT, 'src', 'renderer', 'projects'))).toBe(false);
    });
  });
});
