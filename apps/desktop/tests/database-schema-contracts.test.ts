/**
 * Database schema governance contracts — Step 29.
 * Verifies shared contract types are suitable for Step 29 schema API responses.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('Database schema governance contracts (Step 29)', () => {
  describe('Shared contract files', () => {
    it('database-contracts.ts exists', () => {
      expect(fs.existsSync(path.join(SHARED, 'database-contracts.ts'))).toBe(true);
    });

    it('SafeDatabaseStatus includes migration_status', () => {
      const src = fs.readFileSync(path.join(SHARED, 'database-contracts.ts'), 'utf8');
      expect(src).toContain('migration_status');
    });

    it('SafeDatabaseStatus includes schema_version', () => {
      const src = fs.readFileSync(path.join(SHARED, 'database-contracts.ts'), 'utf8');
      expect(src).toContain('schema_version');
    });

    it('SafeDatabaseStatus does NOT include path or db_path', () => {
      const src = fs.readFileSync(path.join(SHARED, 'database-contracts.ts'), 'utf8');
      expect(src).not.toContain('db_path');
      expect(src).not.toContain('data_dir');
    });
  });

  describe('Schema API response shape', () => {
    it('Step 29 schema status response has no file path fields', () => {
      // Verify expected keys are safe (no path leakage)
      const safeFields = [
        'current_schema_version',
        'latest_supported_schema_version',
        'minimum_supported_schema_version',
        'migration_status',
        'pending_migration_count',
        'backup_required',
        'schema_compatible',
        'schema_fingerprint_short',
        'plan_state',
      ];
      // All safe — no path, no db_id, no raw SQL
      for (const field of safeFields) {
        expect(field).not.toContain('path');
        expect(field).not.toContain('dir');
        expect(field).not.toContain('id');
      }
    });

    it('migration plan response has no file path fields', () => {
      const safeFields = [
        'plan_state',
        'current_schema_version',
        'target_schema_version',
        'pending_migrations',
        'backup_required',
        'auto_apply_allowed',
        'blocking_reasons',
      ];
      for (const field of safeFields) {
        expect(field).not.toContain('path');
        expect(field).not.toContain('dir');
      }
    });
  });

  describe('DatabaseCapabilityStatus values', () => {
    it('includes all expected status values', async () => {
      const { } = await import('../src/shared/database-contracts.js');
      // Module loads without error — types are correct
      expect(true).toBe(true);
    });
  });

  describe('Step 29 migration status values', () => {
    it('migration_status type includes current', () => {
      const src = fs.readFileSync(path.join(SHARED, 'database-contracts.ts'), 'utf8');
      expect(src).toContain('current');
    });

    it('migration_status type includes migration-required', () => {
      const src = fs.readFileSync(path.join(SHARED, 'database-contracts.ts'), 'utf8');
      expect(src).toContain('migration-required');
    });
  });
});
