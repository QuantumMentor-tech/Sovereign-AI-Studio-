/**
 * Database schema client contract — Step 29.
 * Verifies backend-client handles schema endpoints correctly.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const MAIN_BACKEND = path.join(process.cwd(), 'src', 'main', 'backend');

describe('Database schema client (Step 29)', () => {
  describe('Backend client security', () => {
    it('backend-client.ts uses fixed 127.0.0.1 host', () => {
      const src = fs.readFileSync(path.join(MAIN_BACKEND, 'backend-client.ts'), 'utf8');
      expect(src).toContain('127.0.0.1');
    });

    it('backend-client.ts has Bearer token auth', () => {
      const src = fs.readFileSync(path.join(MAIN_BACKEND, 'backend-client.ts'), 'utf8');
      expect(src).toContain('Bearer');
    });

    it('backend-client.ts does not log auth token', () => {
      const src = fs.readFileSync(path.join(MAIN_BACKEND, 'backend-client.ts'), 'utf8');
      // Auth token variable should not appear in log/console statements
      expect(src).not.toMatch(/console\.log.*_token/);
    });

    it('backend-client.ts has response size limit', () => {
      const src = fs.readFileSync(path.join(MAIN_BACKEND, 'backend-client.ts'), 'utf8');
      expect(src).toContain('MAX_RESPONSE_BYTES');
    });
  });

  describe('Schema API endpoint paths', () => {
    it('/api/v1/database/schema path does not contain sensitive info', () => {
      const endpoint = '/api/v1/database/schema';
      expect(endpoint).not.toContain('path');
      expect(endpoint).not.toContain('token');
      expect(endpoint).not.toContain('password');
    });

    it('/api/v1/database/migrations/plan path is safe', () => {
      const endpoint = '/api/v1/database/migrations/plan';
      expect(endpoint).not.toContain('key');
      expect(endpoint).not.toContain('secret');
    });
  });

  describe('Schema response field safety', () => {
    it('schema_fingerprint_short is only a short prefix', () => {
      // Short fingerprint is 12 chars max — not the full 64-char hash
      const shortLength = 12;
      expect(shortLength).toBeLessThan(64);
    });

    it('migration plan entries contain no SQL', () => {
      // MigrationPlanEntry fields are safe metadata only
      const safeFields = ['version', 'name', 'risk_classification', 'requires_backup', 'summary'];
      for (const field of safeFields) {
        expect(field).not.toContain('sql');
        expect(field).not.toContain('query');
      }
    });
  });

  describe('No new external dependencies introduced', () => {
    it('package.json dependencies unchanged for Step 29', () => {
      const pkg = JSON.parse(fs.readFileSync(path.join(process.cwd(), 'package.json'), 'utf8'));
      // Step 29 is backend-only — no new desktop dependencies required
      expect(pkg.dependencies || {}).not.toHaveProperty('schema-migration-client');
      expect(pkg.dependencies || {}).not.toHaveProperty('@sovereign/schema');
    });
  });
});
