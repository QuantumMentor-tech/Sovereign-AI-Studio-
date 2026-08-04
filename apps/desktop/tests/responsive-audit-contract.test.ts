/**
 * responsive-audit-contract.test.ts
 * Verifies the responsive audit matrix file and contract.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const MATRIX_PATH = join(repoRoot, 'apps', 'desktop', 'tests', 'ui-audit', 'responsive-matrix.json');

describe('Responsive audit contract', () => {
  it('matrix file parses without error', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    expect(data.schema_version).toBe('1.0');
    expect(Array.isArray(data.scenarios)).toBe(true);
  });

  it('viewport scenario IDs are unique', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const ids = data.scenarios.map((s: { id: string }) => s.id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it('minimum supported viewport (900x600) is present', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    expect(data.minimum_supported_viewport.width).toBe(900);
    expect(data.minimum_supported_viewport.height).toBe(600);
    const has900x600 = data.scenarios.some(
      (s: { viewport: { width: number; height: number } }) =>
        s.viewport.width === 900 && s.viewport.height === 600
    );
    expect(has900x600).toBe(true);
  });

  it('all required viewport sizes are present', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const required = [
      { width: 900, height: 600 },
      { width: 1024, height: 640 },
      { width: 1180, height: 720 },
      { width: 1280, height: 800 },
      { width: 1366, height: 768 },
      { width: 1440, height: 900 },
    ];
    for (const vp of required) {
      const found = data.scenarios.some(
        (s: { viewport: { width: number; height: number } }) =>
          s.viewport.width === vp.width && s.viewport.height === vp.height
      );
      expect(found, `Missing viewport ${vp.width}x${vp.height}`).toBe(true);
    }
  });

  it('200% zoom scenario exists', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const has200 = data.scenarios.some(
      (s: { zoom_factor: number }) => s.zoom_factor === 2.0
    );
    expect(has200).toBe(true);
  });

  it('400% zoom assessment scenario exists', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const has400 = data.scenarios.some(
      (s: { zoom_factor: number; assessment_only?: boolean }) =>
        s.zoom_factor === 4.0 && s.assessment_only === true
    );
    expect(has400).toBe(true);
  });

  it('Dashboard route is audited', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const hasDashboard = data.scenarios.some(
      (s: { route: string }) => s.route === 'home'
    );
    expect(hasDashboard).toBe(true);
  });

  it('Settings route is audited', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const hasSettings = data.scenarios.some(
      (s: { route: string }) => s.route === 'settings'
    );
    expect(hasSettings).toBe(true);
  });

  it('placeholder page is audited', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    const hasPlaceholder = data.scenarios.some(
      (s: { route: string }) => ['models', 'agents', 'knowledge', 'tools'].includes(s.route)
    );
    expect(hasPlaceholder).toBe(true);
  });

  it('all viewport dimensions are positive integers', () => {
    const data = JSON.parse(readFileSync(MATRIX_PATH, 'utf8'));
    for (const s of data.scenarios) {
      expect(s.viewport.width).toBeGreaterThan(0);
      expect(s.viewport.height).toBeGreaterThan(0);
      expect(Number.isInteger(s.viewport.width)).toBe(true);
      expect(Number.isInteger(s.viewport.height)).toBe(true);
    }
  });

  it('responsive audit script does not include network calls', () => {
    const src = readFileSync(
      resolve(__dirname, '../scripts/ui-responsive-audit.mjs'),
      'utf8'
    );
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('XMLHttpRequest');
    expect(src).not.toContain('https://');
  });
});
