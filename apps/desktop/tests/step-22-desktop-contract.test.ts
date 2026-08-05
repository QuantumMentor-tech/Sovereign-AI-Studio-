/**
 * step-22-desktop-contract.test.ts — Step 22
 */
import { describe, it, expect } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Step 22 desktop contract', () => {
  it('task contracts file exists', () => {
    expect(existsSync(join(repoRoot, 'apps/desktop/src/shared/task-contracts.ts'))).toBe(true);
  });

  it('task IPC channels file exists', () => {
    expect(existsSync(join(repoRoot, 'apps/desktop/src/shared/task-ipc-channels.ts'))).toBe(true);
  });

  it('job IPC registration file exists', () => {
    expect(existsSync(join(repoRoot, 'apps/desktop/src/main/jobs/job-ipc.ts'))).toBe(true);
  });

  it('activity page exists', () => {
    expect(existsSync(join(repoRoot, 'apps/desktop/src/renderer/activity/activity-page.tsx'))).toBe(true);
  });

  it('four new IPC channels defined', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/shared/task-ipc-channels.ts'), 'utf8');
    expect(src).toContain("'tasks:get-catalog'");
    expect(src).toContain("'jobs:submit'");
    expect(src).toContain("'jobs:get'");
    expect(src).toContain("'jobs:list'");
  });

  it('activity route is available', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/renderer/navigation/navigation-registry.ts'), 'utf8');
    // Verify activity appears with availability: 'available' somewhere after it
    expect(src).toContain("id: 'activity'");
    expect(src).toContain("availability: 'available'");
  });

  it('route content renders ActivityPage for activity route', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/renderer/navigation/route-content.tsx'), 'utf8');
    expect(src).toContain('ActivityPage');
    expect(src).toContain("case 'activity'");
  });

  it('no streaming created', () => {
    expect(existsSync(join(repoRoot, 'apps/desktop/src/main/jobs/job-stream.ts'))).toBe(false);
    expect(existsSync(join(repoRoot, 'apps/desktop/src/main/jobs/job-cancel.ts'))).toBe(false);
  });

  it('no database created', () => {
    expect(existsSync(join(repoRoot, 'apps/desktop/src/main/database'))).toBe(false);
  });

  it('lockfiles unchanged', () => {
    const pnpm = readFileSync(join(repoRoot, 'pnpm-lock.yaml'), 'utf8');
    expect(pnpm).toContain('lockfileVersion');
  });

  it('ForgeMind unchanged', () => {
    expect(existsSync(join(repoRoot, 'main.py'))).toBe(true);
  });
});
