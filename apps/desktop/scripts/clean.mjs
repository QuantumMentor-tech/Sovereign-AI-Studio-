/**
 * Clean script — removes apps/desktop/dist only.
 * Uses Node standard library only.
 * Must not remove: source files, node_modules, lockfiles, user data, ForgeMind files.
 */

import { rm, stat } from 'node:fs/promises';
import { resolve, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const desktopRoot = resolve(__dirname, '..');
const distPath = resolve(desktopRoot, 'dist');

// Safety check: target must remain inside apps/desktop
const rel = relative(desktopRoot, distPath);
if (rel.startsWith('..') || rel === '') {
  console.error('[clean] SAFETY ABORT: dist path escaped desktop directory.');
  process.exit(1);
}

try {
  await stat(distPath);
  await rm(distPath, { recursive: true, force: false });
  console.log('[clean] Removed dist/');
} catch (err) {
  if (/** @type {NodeJS.ErrnoException} */ (err).code === 'ENOENT') {
    console.log('[clean] dist/ does not exist — nothing to clean.');
  } else {
    console.error('[clean] Error:', err);
    process.exit(1);
  }
}
