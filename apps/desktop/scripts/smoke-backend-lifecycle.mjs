/**
 * smoke-backend-lifecycle.mjs — Step 20
 * Lifecycle smoke test — starts backend, verifies ready, restarts, stops.
 * Runs with: pnpm smoke:desktop:backend-lifecycle
 * Requires RUN_BACKEND_INTEGRATION=true to actually run.
 */
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));

if (process.env['RUN_BACKEND_INTEGRATION'] !== 'true') {
  console.log('[smoke] Backend lifecycle smoke test requires RUN_BACKEND_INTEGRATION=true');
  console.log('[smoke] Run: RUN_BACKEND_INTEGRATION=true pnpm smoke:desktop:backend-lifecycle');
  process.exit(0);
}

console.log('[smoke] Backend lifecycle smoke test starting…');
console.log('[smoke] This test starts the real backend process.');

// Dynamic import to avoid issues in non-Electron context
async function run() {
  try {
    const { BackendLifecycleManager } = await import('../src/main/backend/backend-lifecycle-manager.js');
    const mgr = new BackendLifecycleManager();

    console.log('[smoke] Starting backend…');
    await mgr.start();

    if (mgr.state !== 'ready') {
      console.error(`[smoke] FAIL: Expected ready, got ${mgr.state}`);
      process.exit(1);
    }

    console.log(`[smoke] PASS: Backend ready. Version: ${mgr.status.backendVersion ?? 'unknown'}`);

    // Verify no secret in status
    const statusStr = JSON.stringify(mgr.status);
    if (statusStr.includes('AUTH_TOKEN') || /[A-Za-z0-9_-]{64}/.test(statusStr)) {
      console.error('[smoke] FAIL: Token detected in status snapshot');
      process.exit(1);
    }
    console.log('[smoke] PASS: No token in status snapshot');

    console.log('[smoke] Restarting backend…');
    const restartResult = await mgr.restart();
    if (!restartResult.success) {
      console.error(`[smoke] FAIL: Restart failed: ${restartResult.safeMessage}`);
      process.exit(1);
    }
    console.log('[smoke] PASS: Backend restarted');

    console.log('[smoke] Stopping backend…');
    await mgr.stop();
    console.log(`[smoke] PASS: Backend stopped. State: ${mgr.state}`);

    console.log('\n[smoke] All lifecycle checks passed.');
    process.exit(0);

  } catch (err) {
    console.error('[smoke] FATAL:', err instanceof Error ? err.message : String(err));
    process.exit(1);
  }
}

void run();
