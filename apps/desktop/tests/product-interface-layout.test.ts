/**
 * Product interface layout contract tests.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const stylesDir = resolve(__dirname, '..', 'src', 'renderer', 'styles');

function readCss(name: string): string {
  const p = resolve(stylesDir, name);
  return existsSync(p) ? readFileSync(p, 'utf8') : '';
}

describe('Product interface layout contracts', () => {
  it('dashboard CSS exists', () => {
    expect(existsSync(resolve(stylesDir, 'dashboard.css'))).toBe(true);
  });

  it('session-preferences CSS exists', () => {
    expect(existsSync(resolve(stylesDir, 'session-preferences.css'))).toBe(true);
  });

  it('onboarding CSS exists', () => {
    expect(existsSync(resolve(stylesDir, 'onboarding.css'))).toBe(true);
  });

  it('settings CSS exists', () => {
    expect(existsSync(resolve(stylesDir, 'settings.css'))).toBe(true);
  });

  it('compact-density rules exist', () => {
    const css = readCss('session-preferences.css') + readCss('dashboard.css');
    expect(css).toContain('data-density="compact"');
  });

  it('reduced-motion rules exist', () => {
    const css = readCss('session-preferences.css');
    expect(css).toContain('data-motion="reduced"');
  });

  it('dashboard grid is responsive', () => {
    const css = readCss('dashboard.css');
    expect(css).toContain('auto-fill');
  });

  it('no hardcoded hex colors in session-preferences CSS', () => {
    const css = readCss('session-preferences.css');
    expect(css).not.toMatch(/#[0-9A-Fa-f]{3,8}(?![0-9A-Fa-f])/);
  });

  it('no hardcoded hex colors in dashboard CSS', () => {
    const css = readCss('dashboard.css');
    expect(css).not.toMatch(/#[0-9A-Fa-f]{3,8}(?![0-9A-Fa-f])/);
  });
});
