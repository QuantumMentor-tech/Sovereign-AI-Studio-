/**
 * Health responsive and structural contracts — Step 24.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const HEALTH_ROOT = path.join(process.cwd(), 'src', 'renderer', 'health');
const SHARED_ROOT = path.join(process.cwd(), 'src', 'shared');
const STYLES_ROOT = path.join(process.cwd(), 'src', 'renderer', 'styles');

describe('Health responsive contract', () => {
  it('health.css uses only design tokens', () => {
    const src = fs.readFileSync(path.join(STYLES_ROOT, 'health.css'), 'utf8');
    // No hardcoded hex colors
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,6}/);
    // Uses CSS custom properties
    expect(src).toContain('var(--sov-');
  });

  it('component-health-row uses design tokens for colors', () => {
    const src = fs.readFileSync(path.join(HEALTH_ROOT, 'component-health-row.tsx'), 'utf8');
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,6}/);
    expect(src).toContain('var(--sov-');
  });

  it('system-health-panel uses design tokens', () => {
    const src = fs.readFileSync(path.join(HEALTH_ROOT, 'system-health-panel.tsx'), 'utf8');
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,6}/);
  });

  it('health-contracts.ts exports HealthSnapshot', () => {
    const src = fs.readFileSync(path.join(SHARED_ROOT, 'health-contracts.ts'), 'utf8');
    expect(src).toContain('HealthSnapshot');
    expect(src).toContain('INITIAL_HEALTH_SNAPSHOT');
  });

  it('health-ipc-channels.ts exports 3 channels', () => {
    const src = fs.readFileSync(path.join(SHARED_ROOT, 'health-ipc-channels.ts'), 'utf8');
    expect(src).toContain('health:get');
    expect(src).toContain('health:refresh');
    expect(src).toContain('health:changed');
  });
});
