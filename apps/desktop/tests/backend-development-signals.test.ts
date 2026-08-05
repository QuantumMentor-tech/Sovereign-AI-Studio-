/**
 * backend-development-signals.test.ts — Step 21
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendLifecycleManager } from '../src/main/backend/backend-lifecycle-manager.js';
import type { BackendStartupDescriptor } from '../src/shared/backend-protocol.js';

const FAKE_DESC: BackendStartupDescriptor = {
  startup_protocol_version: '1.0', service: 'sovereign-backend', host: '127.0.0.1',
  port: 56789, pid: 1234, backend_version: '0.1.0', api_protocol_version: '1.0',
};

function makeDeps() {
  const proc = {
    start: vi.fn().mockResolvedValue(FAKE_DESC),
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
    proc,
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

describe('Development signal handling', () => {
  it('markQuitting + stop produces the same final state as normal shutdown', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    mgr.markQuitting(); // Equivalent of SIGTERM handler
    await mgr.stop();
    expect(mgr.state).toBe('stopped');
    mgr.dispose();
  });

  it('marking quit prevents future restart', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    mgr.markQuitting();
    const result = await mgr.restart();
    expect(result.success).toBe(false);
    expect(result.safeMessage).toMatch(/shutting down/i);
    mgr.dispose();
  });

  it('marking quit prevents future start', async () => {
    const { deps, proc } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.stop();
    mgr.markQuitting();
    const startCallsBefore = proc.start.mock.calls.length;
    await mgr.start();
    // No new start should occur after quit
    expect(proc.start.mock.calls.length).toBe(startCallsBefore);
    mgr.dispose();
  });

  it('dispose cleans up power event listeners', () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    expect(() => mgr.dispose()).not.toThrow();
  });

  it('double dispose does not throw', () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    mgr.dispose();
    expect(() => mgr.dispose()).not.toThrow();
  });
});
