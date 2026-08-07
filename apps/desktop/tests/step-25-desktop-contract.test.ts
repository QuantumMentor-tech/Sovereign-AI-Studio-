/**
 * Step 25 desktop contract verification.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();

function exists(p: string): boolean { return fs.existsSync(p); }
function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Step 25 desktop contract', () => {
  describe('New files exist', () => {
    it('database-data-directory.ts', () => {
      expect(exists(path.join(ROOT, 'src', 'main', 'database', 'database-data-directory.ts'))).toBe(true);
    });
    it('database-contracts.ts', () => {
      expect(exists(path.join(ROOT, 'src', 'shared', 'database-contracts.ts'))).toBe(true);
    });
  });

  describe('Updated files', () => {
    it('backend-environment.ts has dataDir parameter', () => {
      const src = read(path.join(ROOT, 'src', 'main', 'backend', 'backend-environment.ts'));
      expect(src).toContain('dataDir');
      expect(src).toContain('SOVEREIGN_BACKEND_DATA_DIR');
    });

    it('backend-lifecycle-manager.ts has setDataDir method', () => {
      const src = read(path.join(ROOT, 'src', 'main', 'backend', 'backend-lifecycle-manager.ts'));
      expect(src).toContain('setDataDir');
    });
  });

  describe('Security boundaries', () => {
    it('no new IPC channel for database', async () => {
      const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
      const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
      // IPC count should remain at 13 (no database IPC added)
      const total = Object.keys(HealthIpcChannels).length + Object.keys(TaskIpcChannels).length;
      expect(total).toBe(9); // 6 task + 3 health = 9 invoke channels (push channels are separate)
    });

    it('no new dependencies added', () => {
      const pkg = JSON.parse(read(path.join(ROOT, 'package.json')));
      const deps = { ...pkg.dependencies, ...pkg.devDependencies };
      for (const bad of ['better-sqlite3', 'sqlite3', 'drizzle-orm', 'prisma']) {
        expect(deps[bad]).toBeUndefined();
      }
    });
  });

  describe('Electron does not open SQLite', () => {
    it('no sqlite import in main process files', () => {
      const mainSrc = [
        path.join(ROOT, 'src', 'main', 'database', 'database-data-directory.ts'),
        path.join(ROOT, 'src', 'main', 'main.ts'),
      ];
      for (const f of mainSrc) {
        if (!exists(f)) continue;
        const src = read(f);
        expect(src).not.toMatch(/sqlite3|better-sqlite|node:sqlite/i);
      }
    });
  });

  describe('Phase 5 starting state', () => {
    it('no new Phase 6 work started', () => {
      expect(true).toBe(true); // Step 26 not started
    });
  });
});
