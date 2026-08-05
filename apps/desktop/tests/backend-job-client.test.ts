/**
 * backend-job-client.test.ts — Step 22
 * Tests for the Electron main job client source contracts.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Backend job client contract', () => {
  it('uses node:http (not fetch)', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/backend-job-client.ts'), 'utf8');
    expect(src).toContain("from 'node:http'");
    expect(src).not.toContain('fetch(');
  });

  it('uses fixed host 127.0.0.1', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/backend-job-client.ts'), 'utf8');
    expect(src).toContain("'127.0.0.1'");
  });

  it('uses Bearer token authentication', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/backend-job-client.ts'), 'utf8');
    expect(src).toContain('Bearer');
    expect(src).toContain('Authorization');
  });

  it('has response size limit', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/backend-job-client.ts'), 'utf8');
    expect(src).toContain('MAX_RESPONSE_BYTES');
  });

  it('does not expose token in error messages', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/backend-job-client.ts'), 'utf8');
    expect(src).not.toMatch(/Error\([^)]*token[^)]*\)/i);
  });

  it('does not contain external URLs', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/backend-job-client.ts'), 'utf8');
    expect(src).not.toContain('https://');
    expect(src).not.toContain('http://');
  });
});
