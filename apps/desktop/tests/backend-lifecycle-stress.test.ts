/**
 * backend-lifecycle-stress.test.ts — Step 21
 * Deterministic stress tests using fake dependencies.
 * Bounded iteration count — no infinite loops.
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendLifecycleManager } from '../src/main/backend/backend-lifecycle-manager.js';
import type { BackendStartupDescriptor } from '../src/shared/backend-protocol.js';

const FAKE_DESC: BackendStartupDescriptor = {
  startup_protocol_version: '1.0', service: 'sovereign-backend', host: '127.0.0.1',
  port: 56789, pid: 1234, backend_version: '0.1.0', api_protocol_version: '1.0',
};

function makeDeps(spawnCount?: { value: number }) {
  const proc = {
    start: vi.fn().mockImplementation(async () => {
      if (spawnCount) spawnCount.value++;
      return FAKE_DESC;
    }),
    stop: vi.fn().mockResolvedValue(undefined),
    pid: 1234, isRunning: true,
    getStderrBuffer: vi.fn().mockReturnValue([]),
  };
  const client = {
    checkLiveness: vi.fn().mockResolvedValue(true),
    checkReadiness: vi.fn().mockResolvedValue(undefined),
    getRuntimeMetadata: vi.fn().mockResolvedValue({
      backendVersion: '0.1.0', apiProtocolVersion: '1.0', service: 'sovereign-backend',
      capabilities: { database: 'not-configured', models: 'not-configured', providers: 'disabled', agents: 'not-configured', tools: 'not-configured', memory: 'not-configured' },
    }),
  };
  return {
    proc, client,
    deps: {
      generateToken: () => 'a'.repeat(64),
      resolveCommand: vi.fn().mockReturnValue({ mode: 'development-uv', executable: 'uv', args: [], workingDirectory: '/' }),
      createProcess: () => proc as never,
      createClient: () => client as never,
      setInterval: vi.fn().mockReturnValue(null), clearInterval: vi.fn(),
      setTimeout: vi.fn().mockReturnValue(null), clearTimeout: vi.fn(),
    },
  };
}

describe('Lifecycle stress tests', () => {
  it('repeated start is idempotent: 5 concurrent starts spawn exactly one child', async () => {
    const spawned = { value: 0 };
    const { deps } = makeDeps(spawned);
    const mgr = new BackendLifecycleManager(deps);
    await Promise.all(Array.from({ length: 5 }, () => mgr.start()));
    expect(spawned.value).toBe(1);
    expect(mgr.state).toBe('ready');
    mgr.dispose();
  });

  it('repeated stop is idempotent: 5 stops from ready do not crash', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await Promise.all(Array.from({ length: 5 }, () => mgr.stop()));
    expect(mgr.state).toBe('stopped');
    mgr.dispose();
  });

  it('3 sequential start/stop cycles work correctly', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    for (let i = 0; i < 3; i++) {
      await mgr.start();
      expect(mgr.state).toBe('ready');
      await mgr.stop();
      expect(mgr.state).toBe('stopped');
    }
    mgr.dispose();
  });

  it('status revision increases monotonically across multiple transitions', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    const revisions: number[] = [];
    mgr.on('status-changed', snap => revisions.push(snap.revision));
    await mgr.start();
    await mgr.stop();
    for (let i = 1; i < revisions.length; i++) {
      expect(revisions[i]!).toBeGreaterThan(revisions[i - 1]!);
    }
    mgr.dispose();
  });

  it('no stale event changes status after restart', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.restart();
    // After restart, state should be ready
    expect(mgr.state).toBe('ready');
    // No stale event should have set state to failed/stopped
    mgr.dispose();
  });

  it('history size remains bounded after many transitions', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    // Do many start/stop cycles
    for (let i = 0; i < 30; i++) {
      await mgr.start();
      await mgr.stop();
    }
    const history = mgr._getHistorySnapshot();
    expect(history.length).toBeLessThanOrEqual(50);
    mgr.dispose();
  });

  it('final state is stopped after quit', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    mgr.markQuitting();
    await mgr.stop();
    expect(mgr.state).toBe('stopped');
    mgr.dispose();
  });
});
