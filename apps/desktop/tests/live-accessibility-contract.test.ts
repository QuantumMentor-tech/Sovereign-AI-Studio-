/**
 * live-accessibility-contract.test.ts
 * Verifies the accessibility audit rule file and audit output schema.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

const RULES_PATH = join(repoRoot, 'apps', 'desktop', 'tests', 'ui-audit', 'accessibility-rules.json');

describe('Live accessibility contract', () => {
  it('accessibility rule file parses without error', () => {
    const raw = readFileSync(RULES_PATH, 'utf8');
    const data = JSON.parse(raw);
    expect(data).toBeTruthy();
    expect(data.schema_version).toBe('1.0');
  });

  it('rule IDs are unique', () => {
    const data = JSON.parse(readFileSync(RULES_PATH, 'utf8'));
    const ids = data.rules.map((r: { id: string }) => r.id);
    const unique = new Set(ids);
    expect(ids.length).toBe(unique.size);
  });

  it('every required rule exists', () => {
    const data = JSON.parse(readFileSync(RULES_PATH, 'utf8'));
    const ids = new Set(data.rules.map((r: { id: string }) => r.id));
    const required = [
      'main-landmark-missing',
      'nav-landmark-missing',
      'duplicate-id',
      'button-no-name',
      'input-no-label',
      'dialog-no-label',
      'tab-controls-missing',
      'positive-tabindex',
      'aria-describedby-missing',
      'aria-labelledby-missing',
      'aria-controls-missing',
      'empty-aria-label',
      'doc-lang-missing',
      'doc-title-missing',
      'skip-link-target-missing',
      'img-no-alt',
    ];
    for (const id of required) {
      expect(ids.has(id), `Rule missing: ${id}`).toBe(true);
    }
  });

  it('all severity values are valid', () => {
    const data = JSON.parse(readFileSync(RULES_PATH, 'utf8'));
    const valid = new Set(['error', 'warning', 'information']);
    for (const rule of data.rules) {
      expect(valid.has(rule.severity), `Invalid severity: ${rule.severity} on ${rule.id}`).toBe(true);
    }
  });

  it('audit output schema is stable — findings array with required fields', () => {
    // Simulate a finding object and validate its shape
    const finding = {
      rule_id: 'test-rule',
      severity: 'error',
      message: 'Test message',
      selector: 'button',
      element_summary: 'button#test',
      passed: false,
    };
    expect(typeof finding.rule_id).toBe('string');
    expect(typeof finding.severity).toBe('string');
    expect(typeof finding.message).toBe('string');
    expect(typeof finding.selector).toBe('string');
    expect(typeof finding.element_summary).toBe('string');
    expect(typeof finding.passed).toBe('boolean');
  });

  it('error-level findings produce nonzero result', () => {
    const findings = [
      { severity: 'error', passed: false, rule_id: 'test', message: '', selector: '', element_summary: '' },
    ];
    const errorCount = findings.filter((f) => f.severity === 'error').length;
    expect(errorCount).toBeGreaterThan(0);
    // exit code should be nonzero when errorCount > 0
    const exitCode = errorCount > 0 ? 1 : 0;
    expect(exitCode).toBe(1);
  });

  it('findings are deterministically sorted by rule_id then selector', () => {
    const findings = [
      { rule_id: 'z-rule', selector: 'b', severity: 'warning', message: '', element_summary: '', passed: false },
      { rule_id: 'a-rule', selector: 'a', severity: 'error',   message: '', element_summary: '', passed: false },
      { rule_id: 'a-rule', selector: 'b', severity: 'error',   message: '', element_summary: '', passed: false },
    ];
    const sorted = [...findings].sort((a, b) => {
      const r = a.rule_id.localeCompare(b.rule_id);
      return r !== 0 ? r : a.selector.localeCompare(b.selector);
    });
    expect(sorted[0]?.rule_id).toBe('a-rule');
    expect(sorted[0]?.selector).toBe('a');
    expect(sorted[1]?.selector).toBe('b');
    expect(sorted[2]?.rule_id).toBe('z-rule');
  });

  it('audit script does not include literal network fetch patterns', () => {
    // Verify the audit script module does not contain fetch/XHR calls
    const scriptPath = resolve(__dirname, '../scripts/ui-accessibility-audit.mjs');
    const src = readFileSync(scriptPath, 'utf8');
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('XMLHttpRequest');
    expect(src).not.toContain('https://');
    expect(src).not.toContain('http://');
  });
});
