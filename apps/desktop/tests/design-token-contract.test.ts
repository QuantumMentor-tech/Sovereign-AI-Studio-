/**
 * Design token contract tests — validates JSON catalog and CSS consistency.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dsRoot = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src');
const tokenJsonPath = resolve(dsRoot, 'tokens', 'design-tokens.json');

interface TokenCatalog {
  schema_version: string;
  prefix: string;
  categories: string[];
  tokens: Record<string, string[]>;
}

const catalog = JSON.parse(readFileSync(tokenJsonPath, 'utf8')) as TokenCatalog;

// Read all CSS in the tokens directory
function readTokensCss(): string {
  const files = [
    'primitives.css', 'semantic.css', 'typography.css', 'spacing.css',
    'sizing.css', 'radius.css', 'borders.css', 'elevation.css',
    'motion.css', 'layers.css', 'opacity.css',
  ];
  return files
    .map((f) => readFileSync(resolve(dsRoot, 'tokens', f), 'utf8'))
    .join('\n');
}

const allCss = readTokensCss();

describe('Token JSON catalog', () => {
  it('parses as valid JSON', () => {
    expect(catalog).toBeDefined();
    expect(catalog.schema_version).toBe('1.0');
  });

  it('prefix is --sov-', () => {
    expect(catalog.prefix).toBe('--sov-');
  });

  it('required categories exist', () => {
    const required = ['color-semantic', 'typography', 'spacing', 'sizing', 'radius', 'motion'];
    for (const cat of required) {
      expect(catalog.categories, `Missing category: ${cat}`).toContain(cat);
    }
  });

  it('token names are unique across all categories', () => {
    const allTokens: string[] = Object.values(catalog.tokens).flat();
    const unique = new Set(allTokens);
    expect(unique.size).toBe(allTokens.length);
  });

  it('all token names use --sov- prefix', () => {
    const allTokens: string[] = Object.values(catalog.tokens).flat();
    for (const token of allTokens) {
      expect(token, `Token missing prefix: ${token}`).toMatch(/^--sov-/);
    }
  });
});

describe('Token CSS presence', () => {
  it('every semantic color token appears in CSS', () => {
    const colorTokens = catalog.tokens['color-semantic'] ?? [];
    for (const token of colorTokens) {
      expect(allCss, `Token missing from CSS: ${token}`).toContain(token);
    }
  });

  it('every spacing token appears in CSS', () => {
    const spacingTokens = catalog.tokens['spacing'] ?? [];
    for (const token of spacingTokens) {
      expect(allCss, `Token missing from CSS: ${token}`).toContain(token);
    }
  });

  it('every motion token appears in CSS', () => {
    const motionTokens = catalog.tokens['motion'] ?? [];
    for (const token of motionTokens) {
      expect(allCss, `Token missing from CSS: ${token}`).toContain(token);
    }
  });

  it('every layer token appears in CSS', () => {
    const layerTokens = catalog.tokens['layer'] ?? [];
    for (const token of layerTokens) {
      expect(allCss, `Token missing from CSS: ${token}`).toContain(token);
    }
  });
});

describe('Token ordering', () => {
  it('spacing scale values are ordered by size', () => {
    const css = readFileSync(resolve(dsRoot, 'tokens', 'spacing.css'), 'utf8');
    // Extract rem values
    const vals = Array.from(css.matchAll(/:\s*([\d.]+)rem/g)).map(
      (m) => parseFloat(m[1] ?? '0')
    );
    for (let i = 1; i < vals.length; i++) {
      expect(vals[i]! >= vals[i - 1]!, `Spacing out of order at index ${i}`).toBe(true);
    }
  });

  it('motion durations are non-decreasing', () => {
    const css = readFileSync(resolve(dsRoot, 'tokens', 'motion.css'), 'utf8');
    const vals = Array.from(css.matchAll(/:\s*(\d+)ms/g)).map(
      (m) => parseInt(m[1] ?? '0', 10)
    );
    const nonZero = vals.filter((v) => v > 0);
    for (let i = 1; i < nonZero.length; i++) {
      expect(nonZero[i]! >= nonZero[i - 1]!,
        `Motion duration out of order at index ${i}`).toBe(true);
    }
  });

  it('z-index values are increasing', () => {
    const css = readFileSync(resolve(dsRoot, 'tokens', 'layers.css'), 'utf8');
    const vals = Array.from(css.matchAll(/:\s*(\d+);/g)).map(
      (m) => parseInt(m[1] ?? '0', 10)
    );
    for (let i = 1; i < vals.length; i++) {
      expect(vals[i]! > vals[i - 1]!,
        `Z-index not strictly increasing at index ${i}`).toBe(true);
    }
  });
});
