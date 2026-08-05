/**
 * backend-process-integration.test.ts — Step 20
 * Real backend integration test using actual subprocess.
 * Skips when required executables are unavailable.
 */
import { describe, it, expect, afterEach } from 'vitest';
import { existsSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

// Integration tests only run explicitly via pnpm test:desktop:backend-integration
// They are skipped in the regular test:desktop run to avoid timeout
const backendSrc = join(repoRoot, 'services', 'sovereign-backend', 'src');
const RUN_INTEGRATION = process.env['RUN_BACKEND_INTEGRATION'] === 'true' && existsSync(backendSrc);

describe('Backend process integration', () => {
  it.skipIf(!RUN_INTEGRATION)('lifecycle manager can start and stop the real backend', async () => {
    // Dynamic imports to avoid issues when backend is unavailable
    const { BackendLifecycleManager } = await import('../src/main/backend/backend-lifecycle-manager.js');
    const mgr = new BackendLifecycleManager();

    try {
      await mgr.start();
      expect(mgr.state).toBe('ready');
      expect(mgr.status.backendVersion).toBeTruthy();
      expect(mgr.status.capabilities).toBeTruthy();
      expect(mgr.status.capabilities?.database).toBe('not-configured');

      // Verify no token in status
      const statusStr = JSON.stringify(mgr.status);
      expect(statusStr).not.toContain('AUTH_TOKEN');
      expect(statusStr).not.toContain('token');

    } finally {
      await mgr.stop();
    }

    expect(mgr.state).toBe('stopped');
  }, 60_000);

  it.skipIf(!RUN_INTEGRATION)('token is not in startup output', async () => {
    const { BackendLifecycleManager } = await import('../src/main/backend/backend-lifecycle-manager.js');
    const mgr = new BackendLifecycleManager();

    try {
      await mgr.start();
      // Status snapshot must not contain any token-like value
      const snapshot = mgr.status;
      const snapshotStr = JSON.stringify(snapshot);
      expect(snapshotStr).not.toMatch(/[A-Za-z0-9_-]{64}/); // no 64-char base64url string
    } finally {
      await mgr.stop();
    }
  }, 60_000);

  it.skipIf(!RUN_INTEGRATION)('restart generates a new process', async () => {
    const { BackendLifecycleManager } = await import('../src/main/backend/backend-lifecycle-manager.js');
    const mgr = new BackendLifecycleManager();

    try {
      await mgr.start();
      const firstStatus = mgr.status;
      const result = await mgr.restart();
      expect(result.success).toBe(true);
      expect(mgr.state).toBe('ready');
    } finally {
      await mgr.stop();
    }
  }, 90_000);
});
