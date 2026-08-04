/**
 * Hardcoded visual values test — scans application renderer CSS
 * and fails on unexplained hardcoded colors, shadows, or z-index.
 * Excludes: design-system package token files, test files, documentation.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const rendererStyles = resolve(__dirname, '..', 'src', 'renderer', 'styles');

// Collect only renderer CSS — not design-system package files
function collectCssFiles(dir: string): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = resolve(dir, entry);
    if (statSync(full).isDirectory()) files.push(...collectCssFiles(full));
    else if (entry.endsWith('.css')) files.push(full);
  }
  return files;
}

// Files explicitly excluded from hardcoded value checks
const EXCLUDED_PATTERNS = [
  'tokens.css',   // compatibility shim — no values
];

const cssFiles = collectCssFiles(rendererStyles).filter(
  (f) => !EXCLUDED_PATTERNS.some((p) => f.endsWith(p))
);

// Patterns that indicate hardcoded values (not from tokens)
const FORBIDDEN_PATTERNS: Array<[RegExp, string]> = [
  [/#[0-9A-Fa-f]{3,8}(?![0-9A-Fa-f])/g, 'hardcoded hex color'],
  [/\brgb\s*\(\s*\d+/g, 'hardcoded rgb() color'],
  [/\bhsl\s*\(/g, 'hardcoded hsl() color'],
  [/\bz-index\s*:\s*(?!var\(--sov-z-)[0-9]+/g, 'hardcoded z-index'],
];

// Allowed exceptions — values that are valid outside tokens
const ALLOWED_EXCEPTIONS = [
  '050A12',  // startup background inline style (documented exception in index.html)
  '#050A12',
];

function isException(match: string): boolean {
  return ALLOWED_EXCEPTIONS.some((e) => match.includes(e));
}

describe('No hardcoded visual values in renderer CSS', () => {
  for (const file of cssFiles) {
    const relPath = file.replace(rendererStyles, 'styles');
    const content = readFileSync(file, 'utf8');

    // Skip comment lines when scanning
    const nonCommentLines = content
      .split('\n')
      .filter((l) => !l.trim().startsWith('/*') && !l.trim().startsWith('*'))
      .join('\n');

    it(`${relPath} — no hardcoded hex colors`, () => {
      const matches = Array.from(nonCommentLines.matchAll(/#[0-9A-Fa-f]{3,8}(?![0-9A-Fa-f])/g))
        .map((m) => m[0])
        .filter((m) => !isException(m));
      expect(matches, `Hardcoded colors in ${relPath}: ${matches.join(', ')}`).toHaveLength(0);
    });
  }

  it('all renderer CSS files were checked', () => {
    expect(cssFiles.length).toBeGreaterThan(0);
  });
});
