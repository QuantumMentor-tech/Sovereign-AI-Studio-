/**
 * Development launcher for Sovereign AI Studio desktop.
 * Uses only Node standard-library APIs.
 *
 * Sequence:
 *   1. Resolve local vite and electron executables (no global tools).
 *   2. Build main and preload processes.
 *   3. Start the Vite renderer dev server on 127.0.0.1:5173.
 *   4. Poll the dev URL until Vite is ready (max 30 s).
 *   5. Launch Electron pointing at the loopback dev URL.
 *   6. Clean up all children on exit / Ctrl+C.
 *
 * Limitation: Main and preload changes require a manual application restart in Step 13.
 */

import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const desktopRoot = resolve(__dirname, '..');

// Use the package-local require() to find binary locations without global installs
const require = createRequire(import.meta.url);

function localBin(pkg, binName) {
  try {
    // Resolve the package entry and work up to find node_modules/.bin
    const pkgMain = require.resolve(pkg);
    const nmIndex = pkgMain.lastIndexOf('node_modules');
    if (nmIndex === -1) throw new Error(`Cannot find node_modules for ${pkg}`);
    const nmRoot = pkgMain.slice(0, nmIndex + 'node_modules'.length);
    return resolve(nmRoot, '.bin', binName + (process.platform === 'win32' ? '.cmd' : ''));
  } catch {
    return null;
  }
}

const viteBin     = localBin('vite', 'vite');
const electronBin = localBin('electron', 'electron');

if (!viteBin) {
  console.error('[dev] ERROR: Cannot find local vite binary. Run pnpm install first.');
  process.exit(1);
}
if (!electronBin) {
  console.error('[dev] ERROR: Cannot find local electron binary. Run pnpm install first.');
  process.exit(1);
}

const DEV_URL   = 'http://127.0.0.1:5173';
const POLL_MS   = 300;
const TIMEOUT_S = 30;

const children = [];

function spawnChild(cmd, args, opts = {}) {
  const child = spawn(cmd, args, {
    stdio: 'inherit',
    shell: false,
    cwd: desktopRoot,
    ...opts,
  });
  children.push(child);
  return child;
}

function killAll() {
  for (const child of children) {
    if (!child.killed) {
      try { child.kill('SIGTERM'); } catch { /* ignore */ }
    }
  }
}

process.on('SIGINT',  () => { console.log('\n[dev] Interrupted.'); killAll(); process.exit(0); });
process.on('SIGTERM', () => { killAll(); process.exit(0); });

// ── Step 1: Build main and preload ──────────────────────────────────────────
console.log('[dev] Building main process...');
await new Promise((res, rej) => {
  const p = spawnChild(viteBin, ['build', '--config', 'vite.main.config.ts']);
  p.on('exit', (code) => (code === 0 ? res(undefined) : rej(new Error(`main build exited ${code}`))));
});

console.log('[dev] Building preload...');
await new Promise((res, rej) => {
  const p = spawnChild(viteBin, ['build', '--config', 'vite.preload.config.ts']);
  p.on('exit', (code) => (code === 0 ? res(undefined) : rej(new Error(`preload build exited ${code}`))));
});

// ── Step 2: Start Vite renderer dev server ──────────────────────────────────
console.log('[dev] Starting Vite renderer dev server on 127.0.0.1:5173...');
const viteServer = spawnChild(viteBin, ['--config', 'vite.renderer.config.ts']);

// ── Step 3: Poll until Vite is ready ────────────────────────────────────────
const deadline = Date.now() + TIMEOUT_S * 1000;
let viteReady = false;
while (Date.now() < deadline) {
  try {
    const res = await fetch(DEV_URL, { signal: AbortSignal.timeout(2000) });
    if (res.ok || res.status < 500) { viteReady = true; break; }
  } catch { /* not ready yet */ }
  await sleep(POLL_MS);
}

if (!viteReady) {
  console.error('[dev] ERROR: Vite dev server did not become ready within 30 seconds.');
  killAll();
  process.exit(1);
}

console.log('[dev] Vite ready. Launching Electron...');

// ── Step 4: Launch Electron ─────────────────────────────────────────────────
const electron = spawnChild(
  electronBin,
  ['dist/main/main.js'],
  { env: { ...process.env, SOVEREIGN_DEV_URL: DEV_URL } }
);

electron.on('exit', (code) => {
  console.log(`[dev] Electron exited (${code}).`);
  killAll();
  process.exit(code ?? 0);
});
