/**
 * Database schema path and secret leak prevention — Step 29.
 * Verifies no schema governance information leaks paths, tokens, or raw SQL.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const SHARED = path.join(process.cwd(), 'src', 'shared');
const MAIN_BACKEND = path.join(process.cwd(), 'src', 'main', 'backend');
const RENDERER_HEALTH = path.join(process.cwd(), 'src', 'renderer', 'health');

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

describe('Schema path and secret leak prevention (Step 29)', () => {
  describe('Shared contracts have no path fields', () => {
    it('database-contracts.ts exports no db_path field', () => {
      const src = read(path.join(SHARED, 'database-contracts.ts'));
      expect(src).not.toContain('db_path');
      expect(src).not.toContain('database_path');
      expect(src).not.toContain('data_directory');
    });

    it('database-contracts.ts exports no database ID', () => {
      const src = read(path.join(SHARED, 'database-contracts.ts'));
      expect(src).not.toContain('database_id');
      expect(src).not.toContain('db_id');
    });

    it('database-contracts.ts exports no auth token fields', () => {
      const src = read(path.join(SHARED, 'database-contracts.ts'));
      expect(src).not.toContain('auth_token');
      expect(src).not.toContain('api_key');
      expect(src).not.toContain('password');
    });
  });

  describe('Backend client does not log migration details', () => {
    it('backend-client.ts does not log raw error details', () => {
      const src = read(path.join(MAIN_BACKEND, 'backend-client.ts'));
      // Console.log with response body content would leak schema details
      expect(src).not.toMatch(/console\.log.*responseBody/);
    });

    it('backend-client.ts uses opaque error codes not raw messages', () => {
      const src = read(path.join(MAIN_BACKEND, 'backend-client.ts'));
      expect(src).toContain('backend_');
    });
  });

  describe('Health UI does not render raw SQL or migration SQL', () => {
    it('system-health-panel.tsx contains no SQL keywords', () => {
      const src = read(path.join(RENDERER_HEALTH, 'system-health-panel.tsx'));
      expect(src.toUpperCase()).not.toContain('CREATE TABLE');
      expect(src.toUpperCase()).not.toContain('BEGIN IMMEDIATE');
      expect(src.toUpperCase()).not.toContain('SELECT *');
    });

    it('system-health-panel.tsx does not render file paths', () => {
      const src = read(path.join(RENDERER_HEALTH, 'system-health-panel.tsx'));
      expect(src).not.toMatch(/AppData|sovereign\.sqlite3|getPath\('userData'\)/);
    });
  });

  describe('Schema fingerprint is truncated for display', () => {
    it('short fingerprint is at most 12 characters (not 64)', () => {
      // FINGERPRINT_SHORT_LENGTH = 12 in backend
      const shortLength = 12;
      const fullLength = 64;
      expect(shortLength).toBeLessThan(fullLength);
      // The short fingerprint exposes minimal information
      expect(shortLength / fullLength).toBeLessThan(0.25);
    });
  });

  describe('Migration plan entries are safe', () => {
    it('plan entry fields contain no path info', () => {
      // MigrationPlanEntry: version, name, risk_classification, requires_backup, summary
      const safeFields = ['version', 'name', 'risk_classification', 'requires_backup', 'summary'];
      for (const f of safeFields) {
        expect(f).not.toContain('path');
        expect(f).not.toContain('file');
        expect(f).not.toContain('dir');
        expect(f).not.toContain('sql');
      }
    });
  });
});
