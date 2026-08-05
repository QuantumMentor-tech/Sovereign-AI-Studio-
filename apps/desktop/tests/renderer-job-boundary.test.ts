/**
 * renderer-job-boundary.test.ts — Step 22
 * Renderer must not call backend directly.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const activitySrc = join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'activity');
const jobsSrc     = join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'jobs');

function collectFiles(dir: string): string[] {
  try {
    return readdirSync(dir)
      .filter(f => f.endsWith('.ts') || f.endsWith('.tsx'))
      .map(f => join(dir, f));
  } catch { return []; }
}

const rendererFiles = [...collectFiles(activitySrc), ...collectFiles(jobsSrc)];

describe('Renderer job boundary', () => {
  it('activity files exist', () => {
    expect(rendererFiles.length).toBeGreaterThan(0);
  });

  it('no renderer file uses fetch for backend', () => {
    for (const f of rendererFiles) {
      const src = readFileSync(f, 'utf8');
      if (src.includes('fetch(') && src.includes('127.0.0.1')) {
        throw new Error(`${f} uses fetch with backend URL`);
      }
    }
  });

  it('no renderer file uses Authorization header', () => {
    for (const f of rendererFiles) {
      const src = readFileSync(f, 'utf8');
      if (src.includes("'Authorization'") && src.includes('Bearer')) {
        throw new Error(`${f} uses Authorization header`);
      }
    }
  });

  it('no renderer file imports node:http', () => {
    for (const f of rendererFiles) {
      const src = readFileSync(f, 'utf8');
      expect(src).not.toContain("from 'node:http'");
    }
  });

  it('no renderer file references SOVEREIGN_BACKEND_AUTH_TOKEN', () => {
    for (const f of rendererFiles) {
      const src = readFileSync(f, 'utf8');
      expect(src).not.toContain('SOVEREIGN_BACKEND_AUTH_TOKEN');
    }
  });
});
