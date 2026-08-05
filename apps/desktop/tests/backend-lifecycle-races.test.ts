/**
 * backend-lifecycle-races.test.ts — Step 21
 * Race condition tests using fake dependencies.
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendLifecycleManager } from '../src/main/backend/backend-lifecycle-manager.js';
import type { BackendStartupDescriptor } from '../src/shared/backend-protocol.js';

const FAKE_DESC: BackendStartupDescriptor = {
  startup_protocol_version: '1.0', service: 'sovereign-backend', host: '127.0.0.1',
  port: 56789, pid: 1234, backend_version: '0.1.0', api_protocol_version: '1.0',
};

function makeFakeDeps() {
  const proc = {
    start: vi.fn().mockResolvedValue(FAKE_DESC),
    stop:  vi.fn().mockResolvedValue(undefined),
    pid: 1234, isRunning: true,
    getStderrBuffer: vi.fn().mockReturnValue([]),
  };
  const client = {
    checkLiveness:     vi.fn().mockResolvedValue(true),
    checkReadiness:    vi.fn().mockResolvedValue(undefined),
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

describe('Lifecycle race conditions', () => {
  it('start + start: second start is idempotent (no duplicate child)', async () => {
    const { deps, proc } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await Promise.all([mgr.start(), mgr.start()]);
    // Only one process should have been spawned
    expect(proc.start.mock.calls.length).toBe(1);
    mgr.dispose();
  });

  it('start + stop: stop cancels in-progress start safely', async () => {
    const { deps } = makeFakeDeps();
    // Make start slow to create race condition opportunity
    deps.createProcess = () => ({
      start: vi.fn().mockImplementation(async () => {
        await new Promise(r => setTimeout(r, 10));
        return FAKE_DESC;
      }),
      stop: vi.fn().mockResolvedValue(undefined),
      pid: 1234, isRunning: true,
      getStderrBuffer: vi.fn().mockReturnValue([]),
    } as never);
    const mgr = new BackendLifecycleManager(deps);
    const startP = mgr.start();
    const stopP  = mgr.stop();
    await Promise.allSettled([startP, stopP]);
    // Final state should be stopped or failed — not running with duplicate child
    expect(['stopped', 'failed', 'stopping']).toContain(mgr.state);
    mgr.dispose();
  });

  it('restart + quit: quit wins over restart', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    mgr.markQuitting();
    const result = await mgr.restart();
    expect(result.success).toBe(false);
    expect(result.safeMessage).toMatch(/shutting down/i);
    mgr.dispose();
  });

  it('restart + restart: second restart is rejected (operation in progress)', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const r1 = mgr.restart();
    const r2 = await mgr.restart(); // immediate — should reject
    await r1;
    expect(r2.success).toBe(false);
    mgr.dispose();
  });

  it('final state after start+stop+start is deterministic', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.stop();
    await mgr.start();
    expect(mgr.state).toBe('ready');
    mgr.dispose();
  });
});
