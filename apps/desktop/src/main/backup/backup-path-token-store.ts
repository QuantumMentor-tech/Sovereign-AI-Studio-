/**
 * Backup path token store — Step 30.
 * One-time tokens mapping safe display names to absolute paths.
 * Never persisted. Never logged. Never sent to renderer.
 * Renderer receives only safe_name + token.
 * TTL: 5 minutes. Single-use for mutating operations.
 */
import * as crypto from 'node:crypto';
import type { BackupOperationKind } from '../../shared/backup-recovery-contracts.js';

interface TokenRecord {
  token: string;
  operation_kind: BackupOperationKind;
  absolute_path: string;
  expires_at: number;
  used: boolean;
  overwrite_confirmed: boolean;
}

const _TTL_MS = 5 * 60 * 1000; // 5 minutes

const _store = new Map<string, TokenRecord>();

function _purgeExpired(): void {
  const now = Date.now();
  for (const [tok, rec] of _store.entries()) {
    if (rec.expires_at < now) {
      _store.delete(tok);
    }
  }
}

export function createBackupToken(
  operation_kind: BackupOperationKind,
  absolute_path: string,
  overwrite_confirmed: boolean = false,
): string {
  _purgeExpired();
  const token = crypto.randomUUID();
  _store.set(token, {
    token,
    operation_kind,
    absolute_path,
    expires_at: Date.now() + _TTL_MS,
    used: false,
    overwrite_confirmed,
  });
  return token;
}

export function consumeBackupToken(
  token: string,
  expected_kind: BackupOperationKind,
): { absolute_path: string; overwrite_confirmed: boolean } | null {
  _purgeExpired();
  const rec = _store.get(token);
  if (!rec) return null;
  if (rec.used) return null;
  if (rec.expires_at < Date.now()) {
    _store.delete(token);
    return null;
  }
  if (rec.operation_kind !== expected_kind) return null;
  rec.used = true;
  _store.delete(token);
  return { absolute_path: rec.absolute_path, overwrite_confirmed: rec.overwrite_confirmed };
}

export function clearAllBackupTokens(): void {
  _store.clear();
}
