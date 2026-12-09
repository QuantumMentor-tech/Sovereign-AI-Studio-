/**
 * Backup recovery IPC validation tests — Step 30.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { validateAndConsumeToken, validateConflictResolutions } from '../src/main/backup/backup-recovery-validation.js';
import { createBackupToken, clearAllBackupTokens } from '../src/main/backup/backup-path-token-store.js';

beforeEach(() => {
  clearAllBackupTokens();
});

describe('validateAndConsumeToken', () => {
  it('returns path for valid token', () => {
    const token = createBackupToken('backup-output', '/safe/path.sovbackup');
    const result = validateAndConsumeToken(token, 'backup-output');
    expect(result).not.toBeNull();
    expect(result!.absolute_path).toBe('/safe/path.sovbackup');
  });

  it('returns null for non-string', () => {
    expect(validateAndConsumeToken(123, 'backup-output')).toBeNull();
    expect(validateAndConsumeToken(null, 'backup-output')).toBeNull();
    expect(validateAndConsumeToken(undefined, 'backup-output')).toBeNull();
  });

  it('returns null for wrong kind', () => {
    const token = createBackupToken('backup-output', '/safe/path.sovbackup');
    expect(validateAndConsumeToken(token, 'export-output')).toBeNull();
  });

  it('token is consumed after use', () => {
    const token = createBackupToken('backup-output', '/safe/path.sovbackup');
    validateAndConsumeToken(token, 'backup-output');
    expect(validateAndConsumeToken(token, 'backup-output')).toBeNull();
  });
});

describe('validateConflictResolutions', () => {
  it('accepts empty array', () => {
    expect(validateConflictResolutions([])).toEqual([]);
  });

  it('accepts valid resolution', () => {
    const result = validateConflictResolutions([{
      record_id: 'proj-1',
      entity_kind: 'project',
      resolution: 'keep-local',
    }]);
    expect(result).not.toBeNull();
    expect(result![0]!.resolution).toBe('keep-local');
  });

  it('rejects invalid resolution value', () => {
    const result = validateConflictResolutions([{
      record_id: 'p1',
      entity_kind: 'project',
      resolution: 'delete-all',
    }]);
    expect(result).toBeNull();
  });

  it('rejects unknown entity kind', () => {
    const result = validateConflictResolutions([{
      record_id: 'p1',
      entity_kind: 'unknown-entity',
      resolution: 'skip',
    }]);
    expect(result).toBeNull();
  });

  it('rejects non-array', () => {
    expect(validateConflictResolutions('not-array')).toEqual([]);
    expect(validateConflictResolutions(null)).toEqual([]);
  });
});
