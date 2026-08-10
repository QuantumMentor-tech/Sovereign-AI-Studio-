/**
 * Backup recovery IPC payload validation — Step 30.
 * All inputs from renderer are validated before use.
 * Tokens are validated. Conflict resolutions are validated.
 */
import { consumeBackupToken } from './backup-path-token-store.js';
import type {
  BackupOperationKind,
  ConflictChoice,
} from '../../shared/backup-recovery-contracts.js';

const APPROVED_RESOLUTIONS = new Set(['keep-local', 'use-imported', 'create-copy', 'skip']);
const APPROVED_ENTITY_KINDS = new Set([
  'profile', 'preferences', 'project', 'workspace',
  'model', 'dataset', 'artifact', 'selection',
]);

export interface TokenConsumeResult {
  absolute_path: string;
  overwrite_confirmed: boolean;
}

export function validateAndConsumeToken(
  token: unknown,
  expected_kind: BackupOperationKind,
): TokenConsumeResult | null {
  if (typeof token !== 'string' || !token) return null;
  return consumeBackupToken(token, expected_kind);
}

export function validateConflictResolutions(
  resolutions: unknown,
): ConflictChoice[] | null {
  if (!Array.isArray(resolutions)) return [];
  const result: ConflictChoice[] = [];
  for (const item of resolutions) {
    if (typeof item !== 'object' || item === null) return null;
    const r = item as Record<string, unknown>;
    if (typeof r.record_id !== 'string') return null;
    if (typeof r.entity_kind !== 'string') return null;
    if (typeof r.resolution !== 'string') return null;
    if (!APPROVED_RESOLUTIONS.has(r.resolution)) return null;
    if (!APPROVED_ENTITY_KINDS.has(r.entity_kind)) return null;
    result.push({
      record_id: r.record_id,
      entity_kind: r.entity_kind,
      resolution: r.resolution as ConflictChoice['resolution'],
    });
  }
  return result;
}
