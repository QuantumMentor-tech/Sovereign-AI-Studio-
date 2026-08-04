/**
 * visual-baseline-runner.test.ts
 * Verifies the visual scenario definitions and baseline runner contract.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { readFileSync, existsSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

const SCENARIOS_PATH = join(repoRoot, 'apps', 'desktop', 'tests', 'ui-audit', 'visual-scenarios.json');
const MANIFEST_PATH  = join(repoRoot, 'apps', 'desktop', 'tests', 'visual', 'baseline-manifest.json');
const GITIGNORE_PATH = join(repoRoot, '.gitignore');

describe('Visual baseline runner contract', () => {
  it('visual scenarios file parses without error', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    expect(data.schema_version).toBe('1.0');
    expect(Array.isArray(data.scenarios)).toBe(true);
  });

  it('exactly 5 visual scenarios exist', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    expect(data.scenarios).toHaveLength(5);
  });

  it('scenario IDs are unique', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    const ids = data.scenarios.map((s: { id: string }) => s.id);
    expect(new Set(ids).size).toBe(5);
  });

  it('all five approved scenario IDs are present', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    const ids = new Set(data.scenarios.map((s: { id: string }) => s.id));
    const required = [
      'dashboard-expanded',
      'dashboard-compact',
      'settings-general',
      'onboarding-preferences',
      'models-placeholder',
    ];
    for (const id of required) {
      expect(ids.has(id), `Missing scenario: ${id}`).toBe(true);
    }
  });

  it('all scenario viewport values are positive', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    for (const s of data.scenarios) {
      expect(s.viewport.width).toBeGreaterThan(0);
      expect(s.viewport.height).toBeGreaterThan(0);
    }
  });

  it('dashboard-expanded is at 1280x800', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    const s = data.scenarios.find((s: { id: string }) => s.id === 'dashboard-expanded');
    expect(s.viewport.width).toBe(1280);
    expect(s.viewport.height).toBe(800);
  });

  it('dashboard-compact uses minimum viewport 900x600', () => {
    const data = JSON.parse(readFileSync(SCENARIOS_PATH, 'utf8'));
    const s = data.scenarios.find((s: { id: string }) => s.id === 'dashboard-compact');
    expect(s.viewport.width).toBe(900);
    expect(s.viewport.height).toBe(600);
  });

  it('baseline manifest requires explicit update flag', () => {
    const manifest = JSON.parse(readFileSync(MANIFEST_PATH, 'utf8'));
    expect(manifest.baseline_policy.explicit_update_required).toBe(true);
    expect(manifest.baseline_policy.silent_rewrite_prohibited).toBe(true);
    expect(manifest.baseline_policy.auto_accept_prohibited).toBe(true);
    expect(manifest.baseline_policy.update_flag).toBe('--update-baselines');
  });

  it('baseline manifest default mode is comparison-only', () => {
    const manifest = JSON.parse(readFileSync(MANIFEST_PATH, 'utf8'));
    expect(manifest.baseline_policy.default_mode).toBe('comparison-only');
  });

  it('test-results/visual is ignored by git', () => {
    const gitignore = readFileSync(GITIGNORE_PATH, 'utf8');
    expect(gitignore).toContain('test-results');
  });

  it('baseline manifest confirms no network access', () => {
    const manifest = JSON.parse(readFileSync(MANIFEST_PATH, 'utf8'));
    expect(manifest.update_policy.network_access).toBe(false);
    expect(manifest.validation.network_used).toBe(false);
  });

  it('visual baseline runner script does not contain fetch/network calls', () => {
    const src = readFileSync(
      resolve(__dirname, '../scripts/ui-visual-baseline.mjs'),
      'utf8'
    );
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('https://');
    expect(src).not.toContain('XMLHttpRequest');
  });
});
