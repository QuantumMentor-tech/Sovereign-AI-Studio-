/**
 * Database data directory — Step 25.
 * Tests the main-process trusted data directory resolver.
 */
import { describe, it, expect, vi } from 'vitest';

vi.mock('electron', () => ({
  app: {
    getPath: vi.fn((name: string) => name === 'userData' ? '/test/userData' : '/tmp'),
    getName: vi.fn(() => 'Sovereign AI Studio'),
    getVersion: vi.fn(() => '0.0.0'),
    isPackaged: false,
  },
  ipcMain: { handle: vi.fn(), removeHandler: vi.fn(), on: vi.fn() },
}));

describe('database-data-directory', () => {
  it('resolveTrustedDataDir appends sovereign-data to userData', async () => {
    const mod = await import('../src/main/database/database-data-directory.js');
    const dir = mod.resolveTrustedDataDir();
    expect(dir).toContain('sovereign-data');
    expect(dir).toContain('userData');
  });

  it('ensureTrustedDataDir does not throw', async () => {
    const mod = await import('../src/main/database/database-data-directory.js');
    expect(() => mod.ensureTrustedDataDir('/tmp/test-sov-data')).not.toThrow();
  });

  it('path is derived from Electron userData, not renderer', async () => {
    const { app } = await import('electron');
    const mod = await import('../src/main/database/database-data-directory.js');
    mod.resolveTrustedDataDir();
    expect(app.getPath).toHaveBeenCalledWith('userData');
  });
});
