/**
 * backend-restart.test.ts — Step 20
 * Restart behavior tests using fakes.
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendLifecycleManager } from '../src/main/backend/backend-lifecycle-manager.js';
import type { BackendStartupDescriptor } from '../src/shared/backend-protocol.js';

const FAKE_DESC: BackendStartupDescriptor = {
  startup_protocol_version: '1.0',
  service: 'sovereign-backend',
  host: '127.0.0.1',
  port: 56789,
  pid: 1234,
  backend_version: '0.1.0',
  api_protocol_version: '1.0',
};

function makeDeps() {
  let tokenCount = 0;
  const fakeProcess = {
    start: vi.fn().mockResolvedValue(FAKE_DESC),
    stop: vi.fn().mockResolvedValue(undefined),
    pid: 1234,
    isRunning: true,
    getStderrBuffer: vi.fn().mockReturnValue([]),
  };
  const fakeClient = {
    checkLiveness: vi.fn().mockResolvedValue(true),
    checkReadiness: vi.fn().mockResolvedValue(undefined),
    getRuntimeMetadata: vi.fn().mockResolvedValue({
      backendVersion: '0.1.0',
      apiProtocolVersion: '1.0',
      service: 'sovereign-backend',
      capabilities: { database: 'not-configured', models: 'not-configured', providers: 'disabled', agents: 'not-configured', tools: 'not-configured', memory: 'not-configured' },
    }),
  };
  return {
    fakeProcess,
    fakeClient,
    tokens: [] as string[],
    deps: {
      generateToken: () => { tokenCount++; const t = `tok-${tokenCount}-` + 'x'.repeat(60); return t; },
      resolveCommand: vi.fn().mockReturnValue({ mode: 'development-uv', executable: 'uv', args: [], workingDirectory: '/' }),
      createProcess: () => fakeProcess as never,
      createClient: () => fakeClient as never,
      setInterval: vi.fn().mockReturnValue(null),
      clearInterval: vi.fn(),
      setTimeout: vi.fn().mockReturnValue(null),
      clearTimeout: vi.fn(),
    },
  };
}

describe('Backend restart behavior', () => {
  it('restart from ready returns success', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const result = await mgr.restart();
    expect(result.success).toBe(true);
    expect(mgr.state).toBe('ready');
  });

  it('restart cooldown rejects rapid restarts', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const r1 = await mgr.restart();
    // Immediately try again — should fail cooldown
    const r2 = await mgr.restart();
    expect(r2.success).toBe(false);
    expect(r2.safeMessage).toMatch(/cooldown/i);
  });

  it('duplicate restart is serialized safely', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    // Don't await first restart to simulate concurrent call
    const p1 = mgr.restart();
    const r2 = await mgr.restart();
    await p1;
    // Second restart should report operation in progress
    expect(r2.success).toBe(false);
  });

  it('restart result contains sanitized status (no token)', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const result = await mgr.restart();
    const resultStr = JSON.stringify(result);
    expect(resultStr).not.toContain('AUTH_TOKEN');
    expect(resultStr).not.toContain('token');
  });

  it('status sequence includes restarting', async () => {
    const { deps } = makeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const statuses: string[] = [];
    mgr.on('status-changed', snap => statuses.push(snap.status));
    await mgr.restart();
    expect(statuses).toContain('restarting');
    expect(statuses[statuses.length - 1]).toBe('ready');
  });
});
