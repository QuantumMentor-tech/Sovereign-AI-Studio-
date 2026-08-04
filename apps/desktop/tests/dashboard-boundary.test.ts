/**
 * Dashboard boundary test — scans dashboard source for forbidden patterns.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dashboardDir = resolve(__dirname, '..', 'src', 'renderer', 'dashboard');

function collectTs(dir: string): string[] {
  const files: string[] = [];
  try {
    for (const entry of readdirSync(dir)) {
      const full = resolve(dir, entry);
      if (statSync(full).isDirectory()) files.push(...collectTs(full));
      else if (entry.endsWith('.ts') || entry.endsWith('.tsx')) files.push(full);
    }
  } catch { /* may not exist */ }
  return files;
}

const FORBIDDEN: Array<[RegExp, string]> = [
  [/\bfetch\s*\(/g,          'network fetch'],
  [/localStorage/g,          'localStorage'],
  [/sessionStorage/g,        'sessionStorage'],
  [/indexedDB/g,             'indexedDB'],
  [/document\.cookie/g,      'cookie'],
  [/Math\.random\(\)\s*\*/g, 'random metric generation'],
];

describe('Dashboard boundary', () => {
  for (const file of collectTs(dashboardDir)) {
    const rel = file.replace(dashboardDir, 'dashboard');
    it(`${rel} — no forbidden patterns`, () => {
      const content = readFileSync(file, 'utf8');
      for (const [pattern, label] of FORBIDDEN) {
        expect(content, `${label} found in ${rel}`).not.toMatch(pattern);
      }
    });
  }
});
