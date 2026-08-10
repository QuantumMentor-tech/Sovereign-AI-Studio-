/**
 * Backup and recovery renderer-facing contracts — Step 30.
 * No paths. No tokens. No raw SQL. No archive bytes.
 * Electron main is the exclusive file-system boundary.
 */

/** Result of creating a full backup. */
export interface BackupSummary {
  readonly backup_id: string;
  readonly backup_kind: 'full-database';
  readonly format_version: string;
  readonly database_schema_version: number;
  readonly schema_fingerprint_short: string;
  readonly database_size_bytes: number;
  readonly archive_size_bytes: number;
  readonly created_at: string;
  readonly status: 'completed' | 'in-progress' | 'failed';
}

/** Result of validating a backup archive. */
export interface BackupValidationResult {
  readonly valid: boolean;
  readonly backup_id?: string | null;
  readonly backup_kind?: string | null;
  readonly format_version?: string | null;
  readonly database_schema_version?: number | null;
  readonly schema_fingerprint_short?: string | null;
  readonly created_at?: string | null;
  readonly database_size_bytes?: number | null;
  readonly migration_compatible?: boolean | null;
  readonly pending_migration_count?: number | null;
  readonly error_code?: string | null;
  readonly error_detail?: string | null;
}

/** Result of creating a portable export. */
export interface ExportSummary {
  readonly export_id: string;
  readonly format_version: string;
  readonly source_schema_version: number;
  readonly created_at: string;
  readonly record_counts: Record<string, number>;
  readonly archive_size_bytes: number;
}

/** One entry in an import plan. */
export interface ImportPlanEntry {
  readonly entity_kind: string;
  readonly record_id: string;
  readonly action: 'create' | 'update' | 'skip' | 'conflict' | 'invalid';
  readonly display_name?: string | null;
  readonly conflict_fields: string[];
  readonly reason?: string | null;
}

/** Full import plan summary. */
export interface ImportPlanSummary {
  readonly export_id: string;
  readonly source_schema_version: number;
  readonly source_format_version: string;
  readonly created_at: string;
  readonly entries: ImportPlanEntry[];
  readonly counts: Record<string, number>;
  readonly has_conflicts: boolean;
  readonly has_invalid: boolean;
  readonly can_apply: boolean;
}

/** Conflict resolution choice for import. */
export interface ConflictChoice {
  readonly record_id: string;
  readonly entity_kind: string;
  readonly resolution: 'keep-local' | 'use-imported' | 'create-copy' | 'skip';
}

/** Result of applying a portable import. */
export interface ImportApplyResult {
  readonly success: boolean;
  readonly operation_id: string;
  readonly records_created: number;
  readonly records_updated: number;
  readonly records_skipped: number;
  readonly error_code?: string | null;
  readonly error_detail?: string | null;
}

/** Result of validating a backup for restore. */
export interface RestoreValidationResult {
  readonly valid: boolean;
  readonly backup_id?: string | null;
  readonly format_version?: string | null;
  readonly database_schema_version?: number | null;
  readonly created_at?: string | null;
  readonly database_size_bytes?: number | null;
  readonly migration_compatible?: boolean | null;
  readonly pending_migration_count?: number | null;
  readonly error_code?: string | null;
  readonly error_detail?: string | null;
}

/** Result of applying a full restore. */
export interface RestoreApplyResult {
  readonly success: boolean;
  readonly operation_id: string;
  readonly safety_backup_created: boolean;
  readonly rolled_back: boolean;
  readonly new_schema_version?: number | null;
  readonly error_code?: string | null;
  readonly error_detail?: string | null;
}

/** One recovery history entry — no path. */
export interface RecoveryHistoryEntry {
  readonly operation_id: string;
  readonly operation_type: 'portable-import' | 'full-restore';
  readonly status: 'in-progress' | 'completed' | 'failed' | 'rolled-back';
  readonly source_format_version?: string | null;
  readonly source_schema_version?: number | null;
  readonly created_at: string;
  readonly completed_at?: string | null;
  readonly failure_code?: string | null;
  readonly rolled_back: boolean;
}

/** Dialog cancellation result (not an error). */
export interface DialogCancelledResult {
  readonly cancelled: true;
}

/** Safe filename for display (no absolute path). */
export interface SafeFilename {
  readonly safe_name: string;
  readonly token: string;
  readonly operation_kind: BackupOperationKind;
}

export type BackupOperationKind =
  | 'backup-output'
  | 'export-output'
  | 'import-input'
  | 'restore-input';

/** Type guard for dialog cancelled. */
export function isDialogCancelled(
  result: SafeFilename | DialogCancelledResult | unknown,
): result is DialogCancelledResult {
  return typeof result === 'object' && result !== null && 'cancelled' in result;
}
