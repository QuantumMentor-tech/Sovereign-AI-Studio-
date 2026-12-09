/**
 * Backend log ingestion — Step 24.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';

// Mock the log-writer so we capture calls
vi.mock('../src/main/observability/log-writer.js', () => ({
  writeBackendLog: vi.fn(),
  writeMainLog: vi.fn(),
  initLogWriter: vi.fn(),
  getLogSinkStatus: vi.fn(() => ({ main: 'healthy', backend: 'healthy' })),
}));

import { ingestBackendLogLine } from '../src/main/observability/backend-log-ingestion.js';
import { writeBackendLog } from '../src/main/observability/log-writer.js';

beforeEach(() => {
  vi.clearAllMocks();
});

describe('ingestBackendLogLine', () => {
  it('ignores empty lines', () => {
    ingestBackendLogLine('');
    ingestBackendLogLine('   ');
    expect(writeBackendLog).not.toHaveBeenCalled();
  });

  it('parses valid JSON lines', () => {
    ingestBackendLogLine('{"event":"test","level":"INFO"}');
    expect(writeBackendLog).toHaveBeenCalledOnce();
    const arg = (writeBackendLog as ReturnType<typeof vi.fn>).mock.calls[0]![0];
    expect(arg['event']).toBe('test');
  });

  it('handles non-JSON lines safely', () => {
    ingestBackendLogLine('plain text log line');
    expect(writeBackendLog).toHaveBeenCalledOnce();
  });

  it('strips pid field from backend records', () => {
    ingestBackendLogLine('{"event":"test","pid":1234}');
    const arg = (writeBackendLog as ReturnType<typeof vi.fn>).mock.calls[0]![0];
    expect(arg['pid']).toBeUndefined();
  });

  it('strips token field from backend records', () => {
    ingestBackendLogLine('{"event":"test","token":"secret-value"}');
    const arg = (writeBackendLog as ReturnType<typeof vi.fn>).mock.calls[0]![0];
    expect(arg['token']).toBeUndefined();
  });

  it('adds _source and _ingested_at metadata', () => {
    ingestBackendLogLine('{"event":"test"}');
    const arg = (writeBackendLog as ReturnType<typeof vi.fn>).mock.calls[0]![0];
    expect(arg['_source']).toBe('backend-stderr');
    expect(typeof arg['_ingested_at']).toBe('string');
  });

  it('truncates oversized lines', () => {
    const huge = 'x'.repeat(40_000);
    ingestBackendLogLine(huge);
    const arg = (writeBackendLog as ReturnType<typeof vi.fn>).mock.calls[0]![0];
    const eventStr = String(arg['event'] ?? '');
    expect(eventStr.length).toBeLessThan(35_000);
  });
});
