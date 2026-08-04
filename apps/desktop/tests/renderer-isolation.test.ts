/**
 * Renderer isolation tests — scans renderer source for forbidden Node/Electron imports.
 * This is a source-level scan that complements type-checking.
 * It does not replace architecture controls.
 */
import { describe, it, expect } from 'vitest';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { resolve, extname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const rendererSrc = resolve(__dirname, '..', 'src', 'renderer');

// Also scan navigation, layout, pages, branding, icons

/** Patterns that must not appear in renderer production source */
const FORBIDDEN_IMPORTS = [
  /from\s+['"]electron['"]/,
  /require\s*\(\s*['"]electron['"]\s*\)/,
  /from\s+['"]node:fs['"]/,
  /from\s+['"]node:path['"]/,
  /from\s+['"]node:child_process['"]/,
  /from\s+['"]node:os['"]/,
  /from\s+['"]node:process['"]/,
  /require\s*\(\s*['"]fs['"]\s*\)/,
  /require\s*\(\s*['"]path['"]\s*\)/,
];

/** Direct usage patterns (not just imports) */
const FORBIDDEN_USAGE = [
  /\bipcRenderer\b/,
  /shell\.openExternal/,
];

function collectSourceFiles(dir: string): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = resolve(dir, entry);
    const stat = statSync(full);
    if (stat.isDirectory() && entry !== 'node_modules') {
      files.push(...collectSourceFiles(full));
    } else if (['.ts', '.tsx', '.js', '.jsx'].includes(extname(entry))) {
      files.push(full);
    }
  }
  return files;
}

const rendererFiles = collectSourceFiles(rendererSrc);

describe('Renderer source isolation', () => {
  it('discovers renderer source files', () => {
    expect(rendererFiles.length).toBeGreaterThan(0);
  });

  for (const file of rendererFiles) {
    const rel = file.replace(rendererSrc, 'renderer');

    it(`${rel} — no forbidden imports`, () => {
      const content = readFileSync(file, 'utf8');
      for (const pattern of FORBIDDEN_IMPORTS) {
        expect(content, `Forbidden import in ${rel}: ${pattern}`).not.toMatch(pattern);
      }
    });

    it(`${rel} — no forbidden usage`, () => {
      // Allow in type declaration files
      if (file.endsWith('.d.ts')) return;
      const content = readFileSync(file, 'utf8');
      for (const pattern of FORBIDDEN_USAGE) {
        expect(content, `Forbidden usage in ${rel}: ${pattern}`).not.toMatch(pattern);
      }
    });
  }
});
