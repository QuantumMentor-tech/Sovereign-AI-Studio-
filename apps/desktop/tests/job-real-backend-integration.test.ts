/**
 * job-real-backend-integration.test.ts — Step 22
 * Real backend integration. Requires RUN_BACKEND_INTEGRATION=true.
 */
import { describe, it, expect } from 'vitest';
import { existsSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

const RUN_INTEGRATION = process.env['RUN_BACKEND_INTEGRATION'] === 'true' &&
  existsSync(join(repoRoot, 'services/sovereign-backend/src'));

describe('Real backend job integration', () => {
  it.skipIf(!RUN_INTEGRATION)('full job lifecycle: submit → succeeded', async () => {
    const { BackendLifecycleManager } = await import('../src/main/backend/backend-lifecycle-manager.js');
    const { BackendJobClient } = await import('../src/main/jobs/backend-job-client.js');
    const mgr = new BackendLifecycleManager();

    try {
      await mgr.start();
      expect(mgr.state).toBe('ready');

      // Test job operations via lifecycle manager client access
      const catalog = await mgr.withReadyBackendClient(async (client) => {
        const jobClient = BackendJobClient.fromBackendClient(client);
        return jobClient.getTaskCatalog();
      });
      expect(catalog.tasks.length).toBe(1);
      expect(catalog.tasks[0]?.task_type).toBe('diagnostics.backend-self-check');

      // Submit job
      const snapshot = await mgr.withReadyBackendClient(async (client) => {
        const jobClient = BackendJobClient.fromBackendClient(client);
        return jobClient.submitJob({
          client_request_id: crypto.randomUUID(),
          task_type: 'diagnostics.backend-self-check',
          task_version: '1.0',
          parameters: {},
        });
      });
      expect(['queued', 'running', 'succeeded']).toContain(snapshot.state);

      // Poll to succeeded
      let finalSnapshot = snapshot;
      for (let i = 0; i < 30 && !['succeeded', 'failed', 'timed-out'].includes(finalSnapshot.state); i++) {
        await new Promise(r => setTimeout(r, 300));
        const s = await mgr.withReadyBackendClient(async (client) => {
          const jobClient = BackendJobClient.fromBackendClient(client);
          return jobClient.getJob(snapshot.job_id);
        });
        if (s) finalSnapshot = s;
      }
      expect(finalSnapshot.state).toBe('succeeded');

      // No token in result
      const resultStr = JSON.stringify(finalSnapshot);
      expect(resultStr).not.toContain('AUTH_TOKEN');

    } finally {
      await mgr.stop();
      mgr.dispose();
    }
  }, 60_000);
});
