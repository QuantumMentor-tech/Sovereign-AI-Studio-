/**
 * backend-ipc.test.ts — Step 20
 * IPC channel contract tests.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Backend IPC contract', () => {
  it('IPC channels file defines three backend channels', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/shared/backend-ipc-channels.ts'), 'utf8');
    expect(src).toContain("'backend:get-status'");
    expect(src).toContain("'backend:restart'");
    expect(src).toContain("'backend:status-changed'");
  });

  it('backend-ipc.ts uses sender validation', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-ipc.ts'), 'utf8');
    expect(src).toContain('isSenderApproved');
  });

  it('backend-ipc.ts uses only approved channel constants', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-ipc.ts'), 'utf8');
    expect(src).toContain('BackendIpcChannels');
    expect(src).not.toContain("'backend:get-status'"); // must use constant, not literal
  });

  it('no generic backend proxy channel exists', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/shared/backend-ipc-channels.ts'), 'utf8');
    expect(src).not.toContain('backend:request');
    expect(src).not.toContain('backend:fetch');
    expect(src).not.toContain('backend:proxy');
    expect(src).not.toContain('backend:shell');
  });

  it('backend-ipc does not expose raw process info', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-ipc.ts'), 'utf8');
    expect(src).not.toContain('.pid');
    expect(src).not.toContain('._token');
    expect(src).not.toContain('.host');
  });
});
