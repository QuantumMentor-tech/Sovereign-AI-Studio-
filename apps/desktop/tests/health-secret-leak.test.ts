/**
 * Health secret leak prevention — Step 24.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const HEALTH_ROOT = path.join(process.cwd(), 'src', 'main', 'health');
const RENDERER_HEALTH = path.join(process.cwd(), 'src', 'renderer', 'health');
const SHARED_ROOT = path.join(process.cwd(), 'src', 'shared');

function read(p: string): string {
  return fs.readFileSync(p, 'utf8');
}

describe('Health secret leak prevention', () => {
  it('health-contracts.ts has no port/pid/host/token fields', () => {
    const src = read(path.join(SHARED_ROOT, 'health-contracts.ts'));
    for (const bad of ['_port', '_pid', '_host', '_token', '"port"', '"pid"']) {
      expect(src).not.toContain(bad);
    }
  });

  it('health-ipc.ts does not expose log paths', () => {
    const src = read(path.join(HEALTH_ROOT, 'health-ipc.ts'));
    expect(src).not.toMatch(/AppData|\.jsonl|\.log|\/var\/log/);
  });

  it('system-health-panel does not render paths or restricted actions', () => {
    const src = read(path.join(RENDERER_HEALTH, 'system-health-panel.tsx'));
    expect(src).not.toMatch(/AppData|\.jsonl|getPath/);
    // No interactive log management buttons
    expect(src).not.toMatch(/Open Logs|Delete Logs|Export Logs|Send to Support/i);
  });

  it('backend-health-client uses only fixed path', () => {
    const src = read(path.join(HEALTH_ROOT, 'backend-health-client.ts'));
    expect(src).toContain('/api/v1/health/details');
    // Must not use browser APIs
    expect(src).not.toMatch(/window\.location|window\.fetch|document\./);
    // Must use Node http, not fetch
    expect(src).toContain("'node:http'");
  });

  it('health-monitor does not expose token in logs', () => {
    const src = read(path.join(HEALTH_ROOT, 'health-monitor.ts'));
    // Token is passed to fetchDeepHealth but must not be logged
    expect(src).not.toMatch(/console\.log.*token|writeMainLog.*token/i);
  });
});
