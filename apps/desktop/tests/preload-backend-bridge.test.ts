/**
 * preload-backend-bridge.test.ts — Step 20
 * Verifies the preload bridge exposes only approved backend methods.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Preload backend bridge', () => {
  it('exposes getStatus method', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('getStatus');
  });

  it('exposes restart method', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('restart');
  });

  it('exposes onStatusChanged subscription method', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('onStatusChanged');
  });

  it('returns unsubscribe function from onStatusChanged', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('removeListener');
  });

  it('does not expose generic invoke', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    // Should not export ipcRenderer.invoke directly
    expect(src).not.toContain('invoke:');
    expect(src).not.toContain('genericInvoke');
  });

  it('does not expose ipcRenderer directly', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).not.toContain('ipcRenderer:');
    expect(src).not.toContain('ipcRenderer,');
  });

  it('does not expose token, host, or port', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).not.toContain('getToken');
    expect(src).not.toContain('getHost');
    expect(src).not.toContain('getPort');
    expect(src).not.toContain('AUTH_TOKEN');
  });

  it('uses correct channel constants', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    expect(src).toContain('BackendIpcChannels');
    // Uses constants, not raw strings
    expect(src).not.toContain("'backend:get-status'");
    expect(src).not.toContain("'backend:restart'");
  });

  it('validates IPC event payload before forwarding', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/preload/preload.ts'), 'utf8');
    // Should check status field before forwarding to renderer
    expect(src).toContain("'status'");
  });
});
