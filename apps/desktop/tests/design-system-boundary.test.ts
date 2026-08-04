/**
 * Design-system boundary test — scans source for forbidden imports.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dsComponents = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src');

function collectTsFiles(dir: string): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = resolve(dir, entry);
    if (statSync(full).isDirectory()) files.push(...collectTsFiles(full));
    else if (entry.endsWith('.ts') || entry.endsWith('.tsx')) files.push(full);
  }
  return files;
}

const FORBIDDEN_PATTERNS: Array<[RegExp, string]> = [
  [/from ['"]electron['"]/g, 'electron import'],
  [/from ['"]node:/g, 'Node module import'],
  [/process\.env/g, 'process.env access'],
  [/localStorage/g, 'localStorage access'],
  [/sessionStorage/g, 'sessionStorage access'],
  [/indexedDB/g, 'indexedDB access'],
  [/\bfetch\s*\(/g, 'fetch call'],
  [/XMLHttpRequest/g, 'XMLHttpRequest'],
  [/WebSocket/g, 'WebSocket'],
  [/dangerouslySetInnerHTML/g, 'dangerouslySetInnerHTML'],
  [/from ['"]\.\.\/\.\.\/apps\//g, 'desktop app import'],
  [/from ['"].*services\//g, 'services import'],
  [/from ['"].*legacy\//g, 'legacy import'],
  [/from ['"].*main\.py/g, 'ForgeMind main import'],
];

const tsFiles = collectTsFiles(dsComponents);

describe('Design-system source boundary', () => {
  it('discovers source files', () => {
    expect(tsFiles.length).toBeGreaterThan(0);
  });

  for (const file of tsFiles) {
    const rel = file.replace(dsComponents, 'src');
    it(`${rel} — no forbidden imports or APIs`, () => {
      const content = readFileSync(file, 'utf8');
      for (const [pattern, label] of FORBIDDEN_PATTERNS) {
        expect(content, `${label} found in ${rel}`).not.toMatch(pattern);
      }
    });
  }
});
