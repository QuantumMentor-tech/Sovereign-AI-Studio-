/**
 * backend-lifecycle-manager.test.ts — Step 20
 * Tests lifecycle manager using dependency injection with fakes.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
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

function makeFakeDeps(overrides: Partial<ConstructorParameters<typeof BackendLifecycleManager>[0]> = {}) {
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
      capabilities: {
        database: 'not-configured', models: 'not-configured',
        providers: 'disabled', agents: 'not-configured',
        tools: 'not-configured', memory: 'not-configured',
      },
    }),
  };

  const fakeResolver = vi.fn().mockReturnValue({
    mode: 'development-uv',
    executable: 'uv',
    args: ['run', 'python', '-m', 'sovereign_backend', 'serve'],
    workingDirectory: '/fake/repo',
  });

  return {
    fakeProcess,
    fakeClient,
    fakeResolver,
    deps: {
      generateToken: () => 'a'.repeat(64),
      resolveCommand: fakeResolver,
      createProcess: () => fakeProcess as never,
      createClient: () => fakeClient as never,
      setInterval: vi.fn().mockReturnValue(null),
      clearInterval: vi.fn(),
      setTimeout: vi.fn().mockImplementation((fn: () => void, ms: number) => { setTimeout(fn, 0); return null; }),
      clearTimeout: vi.fn(),
      ...overrides,
    },
  };
}

describe('BackendLifecycleManager', () => {
  it('starts in idle state', () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    expect(mgr.state).toBe('idle');
  });

  it('transitions to ready after successful start', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.state).toBe('ready');
  });

  it('duplicate start is prevented', async () => {
    const { deps, fakeProcess } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    const callsBefore = fakeProcess.start.mock.calls.length;
    await mgr.start(); // duplicate
    expect(fakeProcess.start.mock.calls.length).toBe(callsBefore);
  });

  it('transitions to unavailable when command resolver returns unavailable', async () => {
    const { deps } = makeFakeDeps();
    deps.resolveCommand = vi.fn().mockReturnValue({ mode: 'repository-root-not-found' });
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.state).toBe('unavailable');
    expect(mgr.status.status).toBe('unavailable');
  });

  it('transitions to failed when readiness check fails', async () => {
    const { deps, fakeClient } = makeFakeDeps();
    fakeClient.checkReadiness = vi.fn().mockRejectedValue(new Error('backend_authentication_failed'));
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.state).toBe('failed');
  });

  it('transitions to failed when metadata fetch fails', async () => {
    const { deps, fakeClient } = makeFakeDeps();
    fakeClient.getRuntimeMetadata = vi.fn().mockRejectedValue(new Error('backend_metadata_invalid'));
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.state).toBe('failed');
  });

  it('status snapshot is ready after start', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.status.status).toBe('ready');
    expect(mgr.status.backendVersion).toBe('0.1.0');
  });

  it('generates a new token on restart', async () => {
    const tokens: string[] = [];
    let callCount = 0;
    const { deps } = makeFakeDeps();
    deps.generateToken = () => {
      callCount++;
      const t = `token-${callCount}-` + 'x'.repeat(64 - `token-${callCount}-`.length);
      tokens.push(t);
      return t;
    };
    deps.setTimeout = vi.fn().mockImplementation((_fn: () => void, _ms: number) => null);
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.restart();
    expect(tokens.length).toBeGreaterThanOrEqual(2);
    expect(tokens[0]).not.toBe(tokens[1]);
  });

  it('stop transitions to stopped', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    await mgr.stop();
    expect(mgr.state).toBe('stopped');
  });

  it('canRestart is true when ready', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.status.canRestart).toBe(true);
  });

  it('canRetry is true when failed', async () => {
    const { deps, fakeClient } = makeFakeDeps();
    fakeClient.checkReadiness = vi.fn().mockRejectedValue(new Error('backend_readiness_failed'));
    const mgr = new BackendLifecycleManager(deps);
    await mgr.start();
    expect(mgr.status.canRetry).toBe(true);
  });

  it('emits status-changed event', async () => {
    const { deps } = makeFakeDeps();
    const mgr = new BackendLifecycleManager(deps);
    const events: string[] = [];
    mgr.on('status-changed', (snap) => events.push(snap.status));
    await mgr.start();
    expect(events).toContain('starting');
    expect(events).toContain('ready');
  });
});
