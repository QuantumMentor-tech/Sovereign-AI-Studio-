/**
 * Backup and recovery contract tests — Step 30.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';
import {
  isDialogCancelled,
} from '../src/shared/backup-recovery-contracts.js';
import { BackupRecoveryIpcChannels } from '../src/shared/backup-recovery-ipc-channels.js';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('backup-recovery-contracts', () => {
  it('backup-recovery-contracts.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'backup-recovery-contracts.ts'))).toBe(true);
  });

  it('backup-recovery-ipc-channels.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'backup-recovery-ipc-channels.ts'))).toBe(true);
  });

  it('has 13 IPC channels', () => {
    expect(Object.keys(BackupRecoveryIpcChannels)).toHaveLength(13);
  });

  it('all channel values are unique', () => {
    const values = Object.values(BackupRecoveryIpcChannels);
    expect(new Set(values).size).toBe(values.length);
  });

  it('isDialogCancelled detects cancelled result', () => {
    expect(isDialogCancelled({ cancelled: true })).toBe(true);
    expect(isDialogCancelled({ token: 'abc', safe_name: 'test.sovbackup', operation_kind: 'backup-output' })).toBe(false);
    expect(isDialogCancelled(null)).toBe(false);
  });

  it('channel names follow backup: export: import: recovery: prefixes', () => {
    const values = Object.values(BackupRecoveryIpcChannels);
    for (const v of values) {
      expect(['backup:', 'export:', 'import:', 'recovery:'].some(p => v.startsWith(p))).toBe(true);
    }
  });

  it('no path, token, or secret in contract type names', () => {
    const src = fs.readFileSync(path.join(SHARED, 'backup-recovery-contracts.ts'), 'utf8');
    expect(src).not.toContain('absolute_path');
    expect(src).not.toContain('db_path');
    expect(src).not.toContain('data_dir');
    expect(src).not.toContain('auth_token');
  });

  it('backup-recovery-ipc-channels no path fields', () => {
    const src = fs.readFileSync(path.join(SHARED, 'backup-recovery-ipc-channels.ts'), 'utf8');
    expect(src).not.toContain('absolute_path');
  });

  it('BACKUP_CREATE channel exists', () => {
    expect(BackupRecoveryIpcChannels.BACKUP_CREATE).toBe('backup:create');
  });

  it('RECOVERY_RESTORE channel exists', () => {
    expect(BackupRecoveryIpcChannels.RECOVERY_RESTORE).toBe('recovery:restore');
  });
});
