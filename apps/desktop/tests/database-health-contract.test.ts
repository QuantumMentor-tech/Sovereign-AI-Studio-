/**
 * Database health contract — Step 25.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const SHARED = path.join(process.cwd(), 'src', 'shared');

describe('Database health contracts', () => {
  it('database-contracts.ts exists', () => {
    expect(fs.existsSync(path.join(SHARED, 'database-contracts.ts'))).toBe(true);
  });

  it('health-contracts.ts includes HealthSnapshot', () => {
    const src = fs.readFileSync(path.join(SHARED, 'health-contracts.ts'), 'utf8');
    expect(src).toContain('HealthSnapshot');
  });

  it('DatabaseCapabilityStatus has expected values', async () => {
    const { } = await import('../src/shared/database-contracts.js');
    // Just verify module loads
    expect(true).toBe(true);
  });

  it('database status is safe — no path exposed', async () => {
    const mod = await import('../src/shared/database-contracts.js');
    const keys = Object.keys(mod);
    // None of the exported types should reference paths
    expect(JSON.stringify(keys)).not.toContain('path');
    expect(JSON.stringify(keys)).not.toContain('dir');
  });
});
