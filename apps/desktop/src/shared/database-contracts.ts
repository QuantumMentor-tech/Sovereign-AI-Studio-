/**
 * Database renderer-facing contracts — Step 25.
 * Status only. No path, no ID, no raw SQL.
 */

export type DatabaseCapabilityStatus = 'not-configured' | 'initializing' | 'active' | 'unavailable';

/** Safe database status for Settings UI. Never includes path or database ID. */
export interface SafeDatabaseStatus {
  readonly capability: DatabaseCapabilityStatus;
  readonly schema_version?: number | null;
  readonly latest_supported_version?: number | null;
  readonly journal_mode?: string | null;
  readonly migration_status?: 'current' | 'migration-required' | 'schema-too-new' | 'unknown';
  readonly integrity?: 'passed' | 'failed' | 'unknown';
}
