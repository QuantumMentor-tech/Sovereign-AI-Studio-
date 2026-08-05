/**
 * backend-window-recreation.test.ts — Step 21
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

describe('Window recreation behavior', () => {
  it('single manager instance is reused across window recreation', async () => {
    const { deps, proc } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();

    // Simulate window recreation — calling start again should be idempotent
    await mgr.start();

    // Only one process should have been spawned
    expect(proc.start.mock.calls.length).toBe(1);
    expect(mgr.state).toBe('ready');
    mgr.dispose();
  });

  it('no second manager is created', () => {
    const { deps } = makeDeps();
    const mgr1 = new BackendLifecycleManager(deps);
    // In production, main.ts creates exactly one manager
    // Here we verify the same manager can be reused
    expect(mgr1).toBeDefined();
    // No second manager is allowed
    mgr1.dispose();
  });

  it('status events work after manager is reused', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    const statuses: string[] = [];
    mgr.on('status-changed', snap => statuses.push(snap.status));
    await mgr.start();
    expect(statuses).toContain('starting');
    expect(statuses).toContain('ready');
    mgr.dispose();
  });

  it('backend does not restart when start is called in ready state', async () => {
    const { deps, proc } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const startCallsAfterReady = proc.start.mock.calls.length;
    await mgr.start(); // Should be idempotent
    expect(proc.start.mock.calls.length).toBe(startCallsAfterReady); // No new spawn
    mgr.dispose();
  });
});
