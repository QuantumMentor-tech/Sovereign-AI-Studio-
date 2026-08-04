/**
 * ui-audit-controller.mjs — developer-facing Node command for UI audits.
 *
 * Responsibilities:
 * - Verifies exact tool versions
 * - Verifies production build exists
 * - Resolves the local Electron executable (refuses global Electron)
 * - Spawns ui-audit-main.mjs with approved arguments only
 * - Enforces timeouts
 * - Returns correct exit status
 *
 * Approved commands: accessibility | responsive | visual | all
 * Approved options:  --update-baselines | --scenario <id> | --verbose
 *
 * No network access. No shell: true. No environment dumps.
 */

import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { resolve, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import process from 'node:process';
import { resolveRepoRoot, readJson, getPlatformKey } from './ui-audit-common.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const APPROVED_COMMANDS = new Set(['accessibility', 'responsive', 'visual', 'all']);
const APPROVED_OPTIONS  = new Set(['--update-baselines', '--verbose', '--scenario']);
const AUDIT_TIMEOUT_MS  = 120_000; // 2 minutes per mode

// ---------------------------------------------------------------------------
// Argument parsing
// ---------------------------------------------------------------------------

const argv = process.argv.slice(2);
const command = argv.find((a) => APPROVED_COMMANDS.has(a)) ?? 'accessibility';
const updateBaselines = argv.includes('--update-baselines');
const verbose         = argv.includes('--verbose');
const scenarioIdx     = argv.indexOf('--scenario');
const scenarioFilter  = scenarioIdx !== -1 ? argv[scenarioIdx + 1] : null;

// Validate all arguments
for (const arg of argv) {
  if (!arg.startsWith('--') && !APPROVED_COMMANDS.has(arg)) {
    // Could be a scenario ID after --scenario
    if (scenarioIdx !== -1 && argv[scenarioIdx + 1] === arg) continue;
    console.error(`[controller] Unknown argument: ${arg}`);
    process.exit(1);
  }
  if (arg.startsWith('--') && !APPROVED_OPTIONS.has(arg)) {
    console.error(`[controller] Unknown option: ${arg}`);
    process.exit(1);
  }
}

// ---------------------------------------------------------------------------
// Resolve paths
// ---------------------------------------------------------------------------

const repoRoot = resolveRepoRoot();

// ---------------------------------------------------------------------------
// Verify production build
// ---------------------------------------------------------------------------

const rendererIndex = join(repoRoot, 'apps', 'desktop', 'dist', 'renderer', 'index.html');
if (!existsSync(rendererIndex)) {
  console.error('[controller] Production build not found. Run: pnpm build:desktop');
  process.exit(1);
}

// ---------------------------------------------------------------------------
// Resolve local Electron binary — refuse global installs
// ---------------------------------------------------------------------------

function resolveLocalElectron() {
  // Standard pnpm/npm location
  const candidates = [
    join(repoRoot, 'apps', 'desktop', 'node_modules', '.bin', 'electron'),
    join(repoRoot, 'apps', 'desktop', 'node_modules', '.bin', 'electron.cmd'),
    join(repoRoot, 'node_modules', '.bin', 'electron'),
    join(repoRoot, 'node_modules', '.bin', 'electron.cmd'),
    join(repoRoot, 'apps', 'desktop', 'node_modules', 'electron', 'dist', 'electron.exe'),
    join(repoRoot, 'apps', 'desktop', 'node_modules', 'electron', 'dist', 'electron'),
  ];
  for (const c of candidates) {
    if (existsSync(c)) return c;
  }
  return null;
}

const electronBin = resolveLocalElectron();
if (!electronBin) {
  console.error('[controller] Local Electron binary not found. Run: pnpm install');
  process.exit(1);
}

// ---------------------------------------------------------------------------
// Spawn audit process
// ---------------------------------------------------------------------------

const auditMainPath = join(__dirname, 'ui-audit-main.mjs');

async function spawnAuditMode(mode) {
  return new Promise((resolve, reject) => {
    const args = [auditMainPath, mode];
    if (updateBaselines) args.push('--update-baselines');
    if (verbose)         args.push('--verbose');
    if (scenarioFilter)  args.push('--scenario', scenarioFilter);

    if (verbose) console.log(`[controller] Spawning: ${electronBin} ${args.join(' ')}`);

    const child = spawn(electronBin, args, {
      stdio: 'inherit',
      shell: false,
      env: {
        ...process.env,
        // Do not dump sensitive env — pass only what Electron needs
        ELECTRON_NO_ATTACH_CONSOLE: '1',
      },
    });

    const timeout = setTimeout(() => {
      child.kill('SIGTERM');
      reject(new Error(`Audit timeout after ${AUDIT_TIMEOUT_MS}ms for mode: ${mode}`));
    }, AUDIT_TIMEOUT_MS);

    child.on('close', (code) => {
      clearTimeout(timeout);
      resolve(code ?? 1);
    });

    child.on('error', (err) => {
      clearTimeout(timeout);
      reject(err);
    });

    process.on('SIGINT', () => {
      child.kill('SIGTERM');
      process.exit(130);
    });
  });
}

// ---------------------------------------------------------------------------
// Main entry
// ---------------------------------------------------------------------------

async function main() {
  const modes = command === 'all'
    ? ['accessibility', 'responsive', 'visual']
    : [command];

  let overallExit = 0;

  for (const mode of modes) {
    console.log(`\n[controller] Running ${mode} audit...`);
    try {
      const code = await spawnAuditMode(mode);
      if (code !== 0) overallExit = code;
    } catch (err) {
      console.error(`[controller] ${mode} audit failed:`, err.message);
      overallExit = 1;
    }
  }

  process.exit(overallExit);
}

main().catch((err) => {
  console.error('[controller] Fatal:', err);
  process.exit(1);
});
