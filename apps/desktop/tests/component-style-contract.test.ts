/**
 * Component style contract tests — static CSS scanning.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dsStyles = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src', 'components', 'styles');

function readAll(dir: string): string {
  let content = '';
  for (const entry of readdirSync(dir)) {
    const full = resolve(dir, entry);
    if (statSync(full).isDirectory()) content += readAll(full);
    else if (entry.endsWith('.css')) content += readFileSync(full, 'utf8');
  }
  return content;
}

const allComponentCss = readAll(dsStyles);

describe('Component CSS style contracts', () => {
  it('component classes use sov- prefix', () => {
    const classes = Array.from(allComponentCss.matchAll(/\.([\w-]+)\s*{/g)).map((m) => m[1] ?? '');
    const nonSov = classes.filter((c) => c.length > 0 && !c.startsWith('sov-') && !c.startsWith('@'));
    expect(nonSov, `Non-sov classes: ${nonSov.join(', ')}`).toHaveLength(0);
  });

  it('component CSS uses design tokens (--sov-)', () => {
    expect(allComponentCss).toContain('--sov-');
  });

  it('no hardcoded hex colors in component CSS', () => {
    const hexPattern = /#[0-9A-Fa-f]{3,8}(?![0-9A-Fa-f])/g;
    const matches = Array.from(allComponentCss.matchAll(hexPattern)).map((m) => m[0]);
    expect(matches, `Hardcoded hex: ${matches.join(', ')}`).toHaveLength(0);
  });

  it('no hardcoded rgb/hsl colors', () => {
    expect(allComponentCss).not.toMatch(/\brgb\s*\(\s*\d+/);
    expect(allComponentCss).not.toMatch(/\bhsl\s*\(/);
  });

  it('no arbitrary z-index values (must use tokens)', () => {
    expect(allComponentCss).not.toMatch(/z-index\s*:\s*(?!var\(--sov-z-)\d{4,}/);
  });

  it('no infinite animation in component CSS', () => {
    expect(allComponentCss).not.toMatch(/animation-iteration-count\s*:\s*infinite(?!\s*;.*sov-spinner)/);
  });

  it('reduced-motion media query covers animated components', () => {
    expect(allComponentCss).toContain('prefers-reduced-motion: reduce');
  });

  it('focus-visible rule exists', () => {
    expect(allComponentCss).toContain(':focus-visible');
  });

  it('disabled-state rule exists', () => {
    expect(allComponentCss).toContain(':disabled');
  });
});
