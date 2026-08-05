/**
 * job-secret-leak.test.ts — Step 22
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Job secret leak prevention', () => {
  it('task IPC channels do not include token channel', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/shared/task-ipc-channels.ts'), 'utf8');
    expect(src).not.toContain('AUTH_TOKEN');
    expect(src).not.toContain('token');
  });

  it('job-ipc.ts does not return token in IPC response', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/jobs/job-ipc.ts'), 'utf8');
    expect(src).not.toContain('AUTH_TOKEN');
    expect(src).not.toContain('_token');
  });

  it('task contracts do not include token field', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/shared/task-contracts.ts'), 'utf8');
    expect(src).not.toMatch(/readonly\s+token:/);
    expect(src).not.toMatch(/readonly\s+auth_token:/);
  });

  it('activity page does not reference backend URL', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/renderer/activity/activity-page.tsx'), 'utf8');
    expect(src).not.toContain('127.0.0.1');
    expect(src).not.toContain('Authorization');
    expect(src).not.toContain('AUTH_TOKEN');
  });

  it('job API context does not use fetch', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/renderer/jobs/job-api-context.tsx'), 'utf8');
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('XMLHttpRequest');
    expect(src).not.toContain('127.0.0.1');
  });
});
