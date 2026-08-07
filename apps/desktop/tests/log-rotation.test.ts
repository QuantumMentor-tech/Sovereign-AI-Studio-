/**
 * Log rotation — Step 24.
 */
import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import { LogRotation, MAX_FILE_BYTES, MAX_ROTATED_FILES, MAX_LINE_BYTES } from '../src/main/observability/log-rotation.js';

let tmpDir: string;
let logPath: string;

beforeEach(() => {
  tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'sov-log-test-'));
  logPath = path.join(tmpDir, 'test.jsonl');
});

afterEach(() => {
  try { fs.rmSync(tmpDir, { recursive: true }); } catch {}
});

describe('LogRotation', () => {
  it('writes a line to the file', async () => {
    const rot = new LogRotation(logPath);
    rot.writeLine('{"event":"test"}');
    await new Promise(r => setTimeout(r, 50));
    const content = fs.readFileSync(logPath, 'utf8');
    expect(content).toContain('{"event":"test"}');
  });

  it('starts healthy', () => {
    const rot = new LogRotation(logPath);
    expect(rot.status).toBe('healthy');
  });

  it('marks degraded on write failure', async () => {
    const rot = new LogRotation('/nonexistent/path/that/does/not/exist/test.jsonl');
    rot.writeLine('test');
    await new Promise(r => setTimeout(r, 50));
    expect(rot.status).toBe('degraded');
  });

  it('truncates oversized lines', async () => {
    const rot = new LogRotation(logPath);
    const big = 'x'.repeat(MAX_LINE_BYTES + 1000);
    rot.writeLine(big);
    await new Promise(r => setTimeout(r, 50));
    const content = fs.readFileSync(logPath, 'utf8');
    expect(content).toContain('truncated');
    expect(Buffer.byteLength(content, 'utf8')).toBeLessThan(MAX_LINE_BYTES + 200);
  });

  it('rotates when file exceeds MAX_FILE_BYTES', async () => {
    const rot = new LogRotation(logPath);
    // Write a 5 MiB+ file
    const line = 'a'.repeat(1024) + '\n';
    fs.writeFileSync(logPath, line.repeat(MAX_FILE_BYTES / 1024 + 1));
    rot.writeLine('after rotation');
    await new Promise(r => setTimeout(r, 100));
    expect(fs.existsSync(`${logPath}.1`)).toBe(true);
  });

  it('constants have expected values', () => {
    expect(MAX_FILE_BYTES).toBe(5 * 1024 * 1024);
    expect(MAX_ROTATED_FILES).toBe(5);
    expect(MAX_LINE_BYTES).toBe(32 * 1024);
  });
});
