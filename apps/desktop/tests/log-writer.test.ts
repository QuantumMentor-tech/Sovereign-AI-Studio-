/**
 * Log writer — Step 24.
 */
import { describe, it, expect, vi, afterEach } from 'vitest';

// Mock electron app before importing log-writer
vi.mock('electron', () => ({
  app: {
    getPath: vi.fn(() => '/tmp/test-logs'),
    getName: vi.fn(() => 'Sovereign AI Studio'),
    getVersion: vi.fn(() => '0.0.0'),
    isPackaged: false,
  },
  ipcMain: { handle: vi.fn(), removeHandler: vi.fn(), on: vi.fn() },
  contextBridge: { exposeInMainWorld: vi.fn() },
  ipcRenderer: { invoke: vi.fn(), on: vi.fn(), removeListener: vi.fn() },
}));

describe('log-writer module', () => {
  it('exports initLogWriter', async () => {
    const mod = await import('../src/main/observability/log-writer.js');
    expect(typeof mod.initLogWriter).toBe('function');
  });

  it('exports writeMainLog', async () => {
    const mod = await import('../src/main/observability/log-writer.js');
    expect(typeof mod.writeMainLog).toBe('function');
  });

  it('exports writeBackendLog', async () => {
    const mod = await import('../src/main/observability/log-writer.js');
    expect(typeof mod.writeBackendLog).toBe('function');
  });

  it('exports getLogSinkStatus', async () => {
    const mod = await import('../src/main/observability/log-writer.js');
    expect(typeof mod.getLogSinkStatus).toBe('function');
  });

  it('writeMainLog does not throw when not initialized', async () => {
    const mod = await import('../src/main/observability/log-writer.js');
    expect(() => mod.writeMainLog('info', 'test')).not.toThrow();
  });

  it('writeBackendLog does not throw when not initialized', async () => {
    const mod = await import('../src/main/observability/log-writer.js');
    expect(() => mod.writeBackendLog({ event: 'test' })).not.toThrow();
  });
});
