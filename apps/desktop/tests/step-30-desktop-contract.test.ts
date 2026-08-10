/**
 * Step 30 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
const SHARED = path.join(ROOT, 'src', 'shared');
const MAIN_BACKUP = path.join(ROOT, 'src', 'main', 'backup');
const RENDERER_SETTINGS = path.join(ROOT, 'src', 'renderer', 'settings');

function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 30 desktop contract', () => {
  describe('New shared files', () => {
    it('backup-recovery-contracts.ts exists', () => {
      expect(exists(path.join(SHARED, 'backup-recovery-contracts.ts'))).toBe(true);
    });
    it('backup-recovery-ipc-channels.ts exists', () => {
      expect(exists(path.join(SHARED, 'backup-recovery-ipc-channels.ts'))).toBe(true);
    });
  });

  describe('New main backup files', () => {
    for (const f of [
      'backup-path-token-store.ts',
      'backup-dialog-service.ts',
      'backend-backup-client.ts',
      'backup-recovery-validation.ts',
      'backup-recovery-ipc.ts',
      'index.ts',
    ]) {
      it(f, () => expect(exists(path.join(MAIN_BACKUP, f))).toBe(true));
    }
  });

  describe('Backup settings panel', () => {
    it('backup-settings-panel.tsx exists', () => {
      expect(exists(path.join(RENDERER_SETTINGS, 'backup-settings-panel.tsx'))).toBe(true);
    });

    it('backup settings panel has unencrypted warning', () => {
      const src = read(path.join(RENDERER_SETTINGS, 'backup-settings-panel.tsx'));
      expect(src.toLowerCase()).toContain('not encrypted');
    });

    it('backup settings panel has no native confirm()', () => {
      const src = read(path.join(RENDERER_SETTINGS, 'backup-settings-panel.tsx'));
      expect(src).not.toContain('window.confirm(');
    });

    it('settings-page.tsx includes backup tab', () => {
      const src = read(path.join(RENDERER_SETTINGS, 'settings-page.tsx'));
      expect(src).toContain('backup');
      expect(src).toContain('BackupSettingsPanel');
    });
  });

  describe('Preload backup surface', () => {
    it('preload.ts imports backup-recovery-ipc-channels', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('backup-recovery-ipc-channels');
    });

    it('preload.ts exposes backup.selectOutput', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('backup:');
      expect(src).toContain('selectOutput');
    });

    it('preload.ts exposes recovery.restore', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      expect(src).toContain('recovery:');
      expect(src).toContain('restore');
    });

    it('preload.ts has 13 backup/recovery operations', () => {
      const src = read(path.join(ROOT, 'src', 'preload', 'preload.ts'));
      const matches = src.match(/BackupRecoveryIpcChannels\.\w+/g);
      expect(matches?.length).toBe(13);
    });
  });

  describe('IPC channel count', () => {
    it('has exactly 13 backup/recovery channels', async () => {
      const { BackupRecoveryIpcChannels } = await import('../src/shared/backup-recovery-ipc-channels.js');
      expect(Object.keys(BackupRecoveryIpcChannels)).toHaveLength(13);
    });
  });

  describe('Step 28 files still intact', () => {
    it('registry-contracts.ts exists', () => {
      expect(exists(path.join(SHARED, 'registry-contracts.ts'))).toBe(true);
    });
    it('database-contracts.ts exists', () => {
      expect(exists(path.join(SHARED, 'database-contracts.ts'))).toBe(true);
    });
  });

  describe('No new renderer routes', () => {
    it('no new top-level renderer directory for backup', () => {
      expect(exists(path.join(ROOT, 'src', 'renderer', 'backup'))).toBe(false);
    });
  });

  describe('backend-backup-client security', () => {
    it('uses 127.0.0.1 fixed host', () => {
      const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
      expect(src).toContain('127.0.0.1');
    });
    it('uses Bearer token auth', () => {
      const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
      expect(src).toContain('Bearer');
    });
    it('has response size limit', () => {
      const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
      expect(src).toContain('MAX_RESPONSE_BYTES');
    });
    it('uses node:http', () => {
      const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
      expect(src).toContain("from 'node:http'");
    });
  });
});
