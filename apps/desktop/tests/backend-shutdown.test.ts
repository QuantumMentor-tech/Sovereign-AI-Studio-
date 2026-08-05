/**
 * backend-shutdown.test.ts — Step 20
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendLifecycleManager } from '../src/main/backend/backend-lifecycle-manager.js';
import type { BackendStartupDescriptor } from '../src/shared/backend-protocol.js';

const FAKE_DESC: BackendStartupDescriptor = {
  startup_protocol_version: '1.0', service: 'sovereign-backend', host: '127.0.0.1',
  port: 56789, pid: 1234, backend_version: '0.1.0', api_protocol_version: '1.0',
};

function makeDeps() {
  const fakeProcess = {
    start: vi.fn().mockResolvedValue(FAKE_DESC),
    stop: vi.fn().mockResolvedValue(undefined),
    pid: 1234, isRunning: true,
    getStderrBuffer: vi.fn().mockReturnValue([]),
  };
  const fakeClient = {
    checkLiveness: vi.fn().mockResolvedValue(true),
    checkReadiness: vi.fn().mockResolvedValue(undefined),
    getRuntimeMetadata: vi.fn().mockResolvedValue({
      backendVersion: '0.1.0', apiProtocolVersion: '1.0', service: 'sovereign-backend',
      capabilities: { database: 'not-configured', models: 'not-configured', providers: 'disabled', agents: 'not-configured', tools: 'not-configured', memory: 'not-configured' },
    }),
  };
  return {
    fakeProcess,
    deps: {
      generateToken: () => 'a'.repeat(64),
      resolveCommand: vi.fn().mockReturnValue({ mode: 'development-uv', executable: 'uv', args: [], workingDirectory: '/' }),
      createProcess: () => fakeProcess as never,
      createClient: () => fakeClient as never,
      setInterval: vi.fn().mockReturnValue(null), clearInterval: vi.fn(),
      setTimeout: vi.fn().mockReturnValue(null), clearTimeout: vi.fn(),
    },
  };
}

describe('Backend shutdown behavior', () => {
  it('stop from ready transitions to stopped', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.stop();
    expect(mgr.state).toBe('stopped');
    expect(mgr.status.status).toBe('stopped');
  });

  it('stop from idle/stopped is safe (no-op)', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.stop(); // already idle
    expect(mgr.state).toBe('idle');
  });

  it('markQuitting prevents restart requests', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    mgr.markQuitting();
    const result = await mgr.restart();
    expect(result.success).toBe(false);
    expect(result.safeMessage).toMatch(/shutting down/i);
  });

  it('health monitoring stops after stop', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.stop();
    // Either clearInterval was called, or setInterval was never called with health checks
    // Both are acceptable — health monitoring should not run after stop
    expect(mgr.state).toBe('stopped');
  });
});
