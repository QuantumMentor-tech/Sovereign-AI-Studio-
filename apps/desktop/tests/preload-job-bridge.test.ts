/**
 * preload-job-bridge.test.ts — Step 22
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Preload job bridge', () => {
  it('preload exposes tasks.getCatalog', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('getCatalog');
  });

  it('preload exposes jobs.submit', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('submit');
  });

  it('preload exposes jobs.get method', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    // The get method is defined inside the jobs object freeze
    expect(src).toContain('GET_JOB');
  });

  it('preload exposes jobs.list', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('list');
  });

  it('preload does not expose generic invoke', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).not.toContain('invoke:');
    expect(src).not.toContain('genericInvoke');
  });

  it('preload uses TaskIpcChannels constants', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('TaskIpcChannels');
  });

  it('preload does not expose token or host', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).not.toContain('getToken');
    expect(src).not.toContain('AUTH_TOKEN');
  });

  it('no event subscription method exists in preload', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).not.toContain('onJobChanged');
    expect(src).not.toContain('onJobCompleted');
  });
});
