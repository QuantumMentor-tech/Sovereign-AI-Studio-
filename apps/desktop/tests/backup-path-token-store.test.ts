/**
 * Backup path token store tests — Step 30.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import {
  createBackupToken,
  consumeBackupToken,
  clearAllBackupTokens,
} from '../src/main/backup/backup-path-token-store.js';

beforeEach(() => {
  clearAllBackupTokens();
});

describe('BackupPathTokenStore', () => {
  it('creates a UUID token', () => {
    const token = createBackupToken('backup-output', '/trusted/path/backup.sovbackup');
    expect(token).toMatch(/^[0-9a-f-]{36}$/);
  });

  it('token is not the absolute path', () => {
    const token = createBackupToken('backup-output', '/trusted/path.sovbackup');
    expect(token).not.toContain('trusted');
    expect(token).not.toContain('/');
  });

  it('consume returns absolute path for correct kind', () => {
    const token = createBackupToken('backup-output', '/trusted/out.sovbackup');
    const result = consumeBackupToken(token, 'backup-output');
    expect(result).not.toBeNull();
    expect(result!.absolute_path).toBe('/trusted/out.sovbackup');
  });

  it('consume is single-use', () => {
    const token = createBackupToken('backup-output', '/trusted/out.sovbackup');
    consumeBackupToken(token, 'backup-output');
    const result2 = consumeBackupToken(token, 'backup-output');
    expect(result2).toBeNull();
  });

  it('consume rejects wrong kind', () => {
    const token = createBackupToken('backup-output', '/trusted/out.sovbackup');
    const result = consumeBackupToken(token, 'import-input');
    expect(result).toBeNull();
  });

  it('consume rejects unknown token', () => {
    const result = consumeBackupToken('not-a-real-token', 'backup-output');
    expect(result).toBeNull();
  });

  it('clearAllTokens removes all tokens', () => {
    const t1 = createBackupToken('backup-output', '/a.sovbackup');
    const t2 = createBackupToken('export-output', '/b.sovexport');
    clearAllBackupTokens();
    expect(consumeBackupToken(t1, 'backup-output')).toBeNull();
    expect(consumeBackupToken(t2, 'export-output')).toBeNull();
  });

  it('different operations produce different tokens', () => {
    const t1 = createBackupToken('backup-output', '/a.sovbackup');
    const t2 = createBackupToken('export-output', '/b.sovexport');
    expect(t1).not.toBe(t2);
  });

  it('overwrite_confirmed default is false', () => {
    const token = createBackupToken('backup-output', '/a.sovbackup');
    const result = consumeBackupToken(token, 'backup-output');
    expect(result!.overwrite_confirmed).toBe(false);
  });

  it('overwrite_confirmed can be set true', () => {
    const token = createBackupToken('backup-output', '/a.sovbackup', true);
    const result = consumeBackupToken(token, 'backup-output');
    expect(result!.overwrite_confirmed).toBe(true);
  });
});
