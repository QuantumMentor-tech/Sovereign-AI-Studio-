/**
 * Backup recovery path leak prevention — Step 30.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const SHARED = path.join(process.cwd(), 'src', 'shared');
const MAIN_BACKUP = path.join(process.cwd(), 'src', 'main', 'backup');

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

describe('Backup recovery path leak prevention', () => {
  it('BackupSummary has no output_path field', () => {
    const src = read(path.join(SHARED, 'backup-recovery-contracts.ts'));
    // BackupSummary interface must not have output_path
    const summaryStart = src.indexOf('BackupSummary');
    const summaryEnd = src.indexOf('}', summaryStart);
    const summaryBlock = src.slice(summaryStart, summaryEnd);
    expect(summaryBlock).not.toContain('output_path');
  });

  it('ExportSummary has no output_path field', () => {
    const src = read(path.join(SHARED, 'backup-recovery-contracts.ts'));
    const exportStart = src.indexOf('ExportSummary');
    const exportEnd = src.indexOf('}', exportStart);
    const exportBlock = src.slice(exportStart, exportEnd);
    expect(exportBlock).not.toContain('output_path');
  });

  it('backend-backup-client uses 127.0.0.1 only', () => {
    const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
    expect(src).toContain('127.0.0.1');
    expect(src).not.toContain('hostname: port');
    expect(src).not.toContain('0.0.0.0');
  });

  it('backend-backup-client has response size limit', () => {
    const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
    expect(src).toContain('MAX_RESPONSE_BYTES');
  });

  it('backend-backup-client uses Bearer auth', () => {
    const src = read(path.join(MAIN_BACKUP, 'backend-backup-client.ts'));
    expect(src).toContain('Bearer');
  });

  it('backup-recovery-ipc never logs absolute_path', () => {
    const src = read(path.join(MAIN_BACKUP, 'backup-recovery-ipc.ts'));
    expect(src).not.toMatch(/console\.log.*absolute_path/);
    expect(src).not.toMatch(/writeMainLog.*absolute_path/);
  });

  it('backup-path-token-store never logs path', () => {
    const src = read(path.join(MAIN_BACKUP, 'backup-path-token-store.ts'));
    expect(src).not.toMatch(/console\.log/);
  });

  it('IPC channels do not include path in channel names', async () => {
    const { BackupRecoveryIpcChannels } = await import('../src/shared/backup-recovery-ipc-channels.js');
    for (const v of Object.values(BackupRecoveryIpcChannels)) {
      expect(v).not.toContain('path');
      expect(v).not.toContain('file');
    }
  });

  it('backup warning states files are unencrypted', () => {
    const src = read(path.join(process.cwd(), 'src', 'renderer', 'settings', 'backup-settings-panel.tsx'));
    expect(src.toLowerCase()).toContain('not encrypted');
  });
});
