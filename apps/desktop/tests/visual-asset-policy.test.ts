/**
 * Visual asset policy tests — scans for external assets and unapproved remote references.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const rendererRoot = resolve(__dirname, '..', 'src', 'renderer');
const dsRoot = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src');

function collectFiles(dir: string, ext: string[]): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = resolve(dir, entry);
    if (statSync(full).isDirectory()) files.push(...collectFiles(full, ext));
    else if (ext.some((e) => entry.endsWith(e))) files.push(full);
  }
  return files;
}

const rendererFiles = [
  ...collectFiles(rendererRoot, ['.tsx', '.ts', '.css']),
  resolve(rendererRoot, 'index.html'),
];

const dsFiles = collectFiles(dsRoot, ['.css']);

describe('No external remote assets in renderer', () => {
  it('no external font URL in renderer files', () => {
    for (const f of rendererFiles) {
      const c = readFileSync(f, 'utf8');
      expect(c, `External font URL found in ${f}`).not.toMatch(
        /@import\s+url\(['"]https?:/i
      );
    }
  });

  it('no external image URL in renderer files', () => {
    for (const f of rendererFiles) {
      const c = readFileSync(f, 'utf8');
      // Only flag actual resource URLs, not text content in documentation
      expect(c, `External image URL found in ${f}`).not.toMatch(
        /src=["']https?:\/\//
      );
    }
  });

  it('no remote CSS import in renderer files', () => {
    for (const f of rendererFiles) {
      const c = readFileSync(f, 'utf8');
      expect(c, `Remote CSS import found in ${f}`).not.toMatch(
        /@import\s+['"]https?:/
      );
    }
  });

  it('no tracking pixel in renderer files', () => {
    for (const f of rendererFiles) {
      const c = readFileSync(f, 'utf8');
      expect(c, `Tracking pixel pattern found in ${f}`).not.toMatch(
        /pixel\.(png|gif|js)|analytics\.|tracking\./i
      );
    }
  });
});

describe('No external assets in design-system package', () => {
  it('no external URL in design-system CSS', () => {
    for (const f of dsFiles) {
      const c = readFileSync(f, 'utf8');
      expect(c, `External URL in ${f}`).not.toMatch(
        /url\(['"]?https?:/
      );
    }
  });
});
