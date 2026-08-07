/**
 * Database path secret leak prevention — Step 25.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();

describe('Database path secret leak prevention', () => {
  it('database-data-directory.ts never exposes path to renderer', () => {
    const src = fs.readFileSync(
      path.join(ROOT, 'src', 'main', 'database', 'database-data-directory.ts'), 'utf8'
    );
    // Never sends path through IPC
    expect(src).not.toMatch(/ipcMain\.handle.*path|send.*dataDir/);
    // Never calls contextBridge
    expect(src).not.toContain('contextBridge');
  });

  it('preload.ts does not expose a database path method', () => {
    const src = fs.readFileSync(
      path.join(ROOT, 'src', 'preload', 'preload.ts'), 'utf8'
    );
    expect(src).not.toMatch(/getDataDir|getDatabasePath|dbPath/);
  });

  it('desktop-bridge.d.ts has no database path field', () => {
    const src = fs.readFileSync(
      path.join(ROOT, 'src', 'renderer', 'types', 'desktop-bridge.d.ts'), 'utf8'
    );
    expect(src).not.toMatch(/dataDir|dbPath|databasePath/);
  });

  it('health-contracts.ts has no path field', () => {
    const src = fs.readFileSync(
      path.join(ROOT, 'src', 'shared', 'health-contracts.ts'), 'utf8'
    );
    expect(src).not.toMatch(/"data_dir"|"db_path"|"database_path"/);
  });

  it('backend-environment.ts DATA_DIR is in child env only', () => {
    const src = fs.readFileSync(
      path.join(ROOT, 'src', 'main', 'backend', 'backend-environment.ts'), 'utf8'
    );
    // Data dir goes into child env, not returned to renderer
    expect(src).toContain('SOVEREIGN_BACKEND_DATA_DIR');
    expect(src).not.toContain('return dataDir');
  });
});
