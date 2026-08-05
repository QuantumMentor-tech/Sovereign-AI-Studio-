/**
 * backend-startup-parser.test.ts — Step 20
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendStartupParser } from '../src/main/backend/backend-startup-parser.js';

const GOOD_DESC = {
  startup_protocol_version: '1.0',
  service: 'sovereign-backend',
  host: '127.0.0.1',
  port: 56789,
  pid: 1234,
  backend_version: '0.1.0',
  api_protocol_version: '1.0',
};

function makeLine(overrides: Record<string, unknown> = {}): string {
  return `SOVEREIGN_BACKEND_READY ${JSON.stringify({ ...GOOD_DESC, ...overrides })}`;
}

describe('BackendStartupParser', () => {
  it('resolves on a complete valid descriptor in one chunk', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from(makeLine() + '\n'));
    const result = await parser.promise;
    expect(result.descriptor.port).toBe(56789);
    expect(result.descriptor.service).toBe('sovereign-backend');
  });

  it('handles descriptor split across chunks', async () => {
    const parser = new BackendStartupParser(1234);
    const line = makeLine() + '\n';
    const mid = Math.floor(line.length / 2);
    parser.feedChunk(Buffer.from(line.slice(0, mid)));
    parser.feedChunk(Buffer.from(line.slice(mid)));
    const result = await parser.promise;
    expect(result.descriptor.port).toBe(56789);
  });

  it('handles CRLF line endings', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from(makeLine() + '\r\n'));
    const result = await parser.promise;
    expect(result.descriptor.host).toBe('127.0.0.1');
  });

  it('ignores lines without the prefix', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from('some other log line\n'));
    parser.feedChunk(Buffer.from(makeLine() + '\n'));
    const result = await parser.promise;
    expect(result.descriptor.pid).toBe(1234);
  });

  it('rejects malformed JSON', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from('SOVEREIGN_BACKEND_READY {not valid json}\n'));
    parser.cancel('backend_start_protocol_error');
    await expect(parser.promise).rejects.toThrow();
  });

  it('rejects wrong service name', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from(makeLine({ service: 'wrong-service' }) + '\n'));
    parser.cancel('backend_service_mismatch');
    await expect(parser.promise).rejects.toThrow();
  });

  it('rejects wrong host', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from(makeLine({ host: '0.0.0.0' }) + '\n'));
    parser.cancel('backend_host_rejected');
    await expect(parser.promise).rejects.toThrow();
  });

  it('rejects invalid port (0)', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from(makeLine({ port: 0 }) + '\n'));
    parser.cancel('backend_port_rejected');
    await expect(parser.promise).rejects.toThrow();
  });

  it('rejects PID mismatch', async () => {
    const parser = new BackendStartupParser(9999);
    parser.feedChunk(Buffer.from(makeLine({ pid: 1234 }) + '\n'));
    parser.cancel('backend_pid_mismatch');
    await expect(parser.promise).rejects.toThrow();
  });

  it('rejects wrong startup protocol version', async () => {
    const parser = new BackendStartupParser(1234);
    parser.feedChunk(Buffer.from(makeLine({ startup_protocol_version: '2.0' }) + '\n'));
    parser.cancel('backend_start_protocol_mismatch');
    await expect(parser.promise).rejects.toThrow();
  });

  it('times out when no descriptor arrives', async () => {
    const parser = new BackendStartupParser(1234);
    parser.startTimeout(50); // 50ms for test
    await expect(parser.promise).rejects.toThrow('backend_start_timeout');
  }, 2000);

  it('can be cancelled', async () => {
    const parser = new BackendStartupParser(1234);
    parser.cancel('backend_spawn_failed');
    await expect(parser.promise).rejects.toThrow('backend_spawn_failed');
  });
});
