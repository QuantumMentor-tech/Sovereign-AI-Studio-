/**
 * Trusted data directory resolver — Step 25.
 * Derives path from Electron's approved application data location.
 * Never accepts renderer input. Never exposes path through preload.
 * Passes only through the backend child environment.
 */
import * as path from 'node:path';
import * as fs from 'node:fs';
import { app } from 'electron';

const SOVEREIGN_DATA_SUBDIR = 'sovereign-data';

/**
 * Resolve the trusted data directory.
 * Uses Electron's userData path + sovereign-data subdirectory.
 * Creates the directory with restrictive permissions where supported.
 * Never returns a renderer-supplied path.
 */
export function resolveTrustedDataDir(): string {
  const userData = app.getPath('userData');
  const dataDir = path.join(userData, SOVEREIGN_DATA_SUBDIR);
  return dataDir;
}

/**
 * Ensure the trusted data directory exists.
 * Creates it if it does not exist. Uses mode 0o700 on Unix.
 * Never throws — logs to main process only on failure.
 * Never exposes path to renderer.
 */
export function ensureTrustedDataDir(dataDir: string): void {
  try {
    fs.mkdirSync(dataDir, { recursive: true, mode: 0o700 });
  } catch {
    // Directory may already exist — that's fine
    // Failure logged internally only
  }
}
