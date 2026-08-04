/**
 * Product interface boundary test — scans Step 17 source for forbidden patterns.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const srcRoot = resolve(__dirname, '..', 'src', 'renderer');

const STEP17_DIRS = ['experience', 'onboarding', 'dashboard', 'settings'];

const FORBIDDEN_PATTERNS: Array<[RegExp, string]> = [
  [/from ['"]electron['"]/g,        'electron import'],
  [/from ['"]node:/g,               'Node module import'],
  [/\bfetch\s*\(/g,                 'fetch call'],
  [/XMLHttpRequest/g,               'XMLHttpRequest'],
  [/WebSocket/g,                    'WebSocket'],
  [/localStorage/g,                 'localStorage'],
  [/sessionStorage/g,               'sessionStorage'],
  [/indexedDB/g,                    'indexedDB'],
  [/document\.cookie/g,             'cookie access'],
  [/navigator\.sendBeacon/g,        'sendBeacon'],
  [/process\.env(?!\[['"]NODE_ENV)/, 'process.env access (non-NODE_ENV)'],
  [/dangerouslySetInnerHTML/g,       'dangerouslySetInnerHTML'],
];

function collectTs(dir: string): string[] {
  const files: string[] = [];
  try {
    for (const entry of readdirSync(dir)) {
      const full = resolve(dir, entry);
      if (statSync(full).isDirectory()) files.push(...collectTs(full));
      else if (entry.endsWith('.ts') || entry.endsWith('.tsx')) files.push(full);
    }
  } catch { /* dir may not exist yet */ }
  return files;
}

const allFiles = STEP17_DIRS.flatMap((d) => collectTs(resolve(srcRoot, d)));

describe('Product interface boundary', () => {
  it('discovers Step 17 source files', () => {
    expect(allFiles.length).toBeGreaterThan(0);
  });

  for (const file of allFiles) {
    const rel = file.replace(srcRoot, 'renderer');
    it(`${rel} — no forbidden APIs`, () => {
      const content = readFileSync(file, 'utf8');
      for (const [pattern, label] of FORBIDDEN_PATTERNS) {
        expect(content, `${label} found in ${rel}`).not.toMatch(pattern);
      }
    });
  }
});
