/**
 * Backend hardware client contract tests — Step 31.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const MAIN_HW = path.join(process.cwd(), 'src', 'main', 'hardware');

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

describe('BackendHardwareClient', () => {
  it('uses node:http not fetch', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).toContain("from 'node:http'");
    expect(src).not.toContain('fetch(');
  });

  it('uses 127.0.0.1 fixed host', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).toContain('127.0.0.1');
  });

  it('uses Bearer auth', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).toContain('Bearer');
  });

  it('has response size limit', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).toContain('MAX_RESPONSE_BYTES');
  });

  it('getCapabilities uses fixed path', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).toContain('/api/v1/hardware/capabilities');
  });

  it('refreshCapabilities uses fixed path', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).toContain('/api/v1/hardware/refresh');
  });

  it('accepts no probe options from renderer', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    // No parameters in getCapabilities/refreshCapabilities that pass renderer input
    expect(src).not.toContain('executable');
    expect(src).not.toContain('probe_options');
    expect(src).not.toContain('driver_path');
  });

  it('does not log auth token', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).not.toMatch(/console\.log.*_config\.token/);
  });
});
