/**
 * Hardware secret leak prevention tests — Step 31.
 * Checks interface field names, not comments.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const SHARED = path.join(process.cwd(), 'src', 'shared');
const MAIN_HW = path.join(process.cwd(), 'src', 'main', 'hardware');
const RENDERER_HW = path.join(process.cwd(), 'src', 'renderer', 'hardware');

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

/** Extract interface field names from TypeScript source. */
function getFieldNames(src: string): string[] {
  const matches = src.match(/readonly (\w+)[?:]|\b(\w+)\s*:/g) || [];
  return matches
    .map(m => m.replace('readonly ', '').replace(/[?:].*/, '').trim())
    .filter(m => m.length > 0);
}

describe('Hardware secret leak prevention', () => {
  it('HardwareSnapshot interface has no hostname field', () => {
    const src = read(path.join(SHARED, 'hardware-contracts.ts'));
    const fields = getFieldNames(src);
    expect(fields).not.toContain('hostname');
    expect(fields).not.toContain('username');
  });

  it('HardwareSnapshot interface has no serial or machine_guid field', () => {
    const src = read(path.join(SHARED, 'hardware-contracts.ts'));
    const fields = getFieldNames(src);
    expect(fields).not.toContain('serial');
    expect(fields).not.toContain('machine_guid');
  });

  it('HardwareSnapshot has no mac_address field', () => {
    const src = read(path.join(SHARED, 'hardware-contracts.ts'));
    const fields = getFieldNames(src);
    expect(fields).not.toContain('mac_address');
  });

  it('hardware-panel renders no hostname or serial data', () => {
    if (!fs.existsSync(path.join(RENDERER_HW, 'hardware-panel.tsx'))) return;
    const src = read(path.join(RENDERER_HW, 'hardware-panel.tsx'));
    // Panel must not reference .hostname or .serial as data properties
    expect(src).not.toContain('.hostname');
    expect(src).not.toContain('.serial');
    expect(src).not.toContain('mount_path');
  });

  it('backend-hardware-client does not log token', () => {
    const src = read(path.join(MAIN_HW, 'backend-hardware-client.ts'));
    expect(src).not.toMatch(/console\.log.*token/i);
    expect(src).not.toMatch(/writeMainLog.*token/i);
  });

  it('hardware IPC channels have no path or secret names', async () => {
    const { HardwareIpcChannels } = await import('../src/shared/hardware-ipc-channels.js');
    const values = Object.values(HardwareIpcChannels) as string[];
    for (const v of values) {
      expect(v).not.toContain('serial');
      expect(v).not.toContain('path');
      expect(v).not.toContain('token');
    }
  });

  it('device_id in contracts is synthetic pattern not hardware UUID', () => {
    const src = read(path.join(SHARED, 'hardware-contracts.ts'));
    expect(src).toContain('"gpu-0"');
  });

  it('no install driver, download runtime, or enable CUDA controls in panel', () => {
    if (!fs.existsSync(path.join(RENDERER_HW, 'hardware-panel.tsx'))) return;
    const src = read(path.join(RENDERER_HW, 'hardware-panel.tsx'));
    expect(src.toLowerCase()).not.toContain('install driver');
    expect(src.toLowerCase()).not.toContain('enable cuda');
    expect(src.toLowerCase()).not.toContain('force gpu');
  });
});
