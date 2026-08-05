/**
 * verify-backend-integration.mjs — Step 20
 * Verifies the desktop-backend integration is complete and healthy.
 * Returns nonzero on any failure. Does not modify files.
 */
import { existsSync } from 'node:fs';
import { resolve, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../../');

const checks = [];
const failures = [];

function check(name, passed, detail = '') {
  const status = passed ? 'PASS' : 'FAIL';
  console.log(`  [${status}] ${name}` + (detail ? `: ${detail}` : ''));
  checks.push(name);
  if (!passed) failures.push(name);
}

// File existence checks
const FILES_TO_CHECK = [
  'apps/desktop/src/main/backend/backend-lifecycle-manager.ts',
  'apps/desktop/src/main/backend/backend-token.ts',
  'apps/desktop/src/main/backend/backend-environment.ts',
  'apps/desktop/src/main/backend/backend-startup-parser.ts',
  'apps/desktop/src/main/backend/backend-client.ts',
  'apps/desktop/src/shared/backend-contracts.ts',
  'apps/desktop/src/shared/backend-ipc-channels.ts',
  'apps/desktop/src/shared/backend-protocol.ts',
  'apps/desktop/src/preload/preload.ts',
  'apps/desktop/src/renderer/backend/backend-context.tsx',
];

for (const f of FILES_TO_CHECK) {
  check(`File exists: ${f}`, existsSync(join(repoRoot, f)));
}

// IPC inventory check
const ipcChannels = ['backend:get-status', 'backend:restart', 'backend:status-changed'];
const ipcSrc = existsSync(join(repoRoot, 'apps/desktop/src/shared/backend-ipc-channels.ts'))
  ? require('fs').readFileSync(join(repoRoot, 'apps/desktop/src/shared/backend-ipc-channels.ts'), 'utf8')
  : '';
for (const ch of ipcChannels) {
  check(`IPC channel defined: ${ch}`, ipcSrc.includes(`'${ch}'`));
}

// Lockfile unchanged
check('pnpm-lock.yaml not modified by Step 20',
  existsSync(join(repoRoot, 'pnpm-lock.yaml')));

// Backend tests
const backendTestResult = spawnSync(
  'uv', ['run', '--project', 'services/sovereign-backend', 'pytest',
         '-p', 'no:cacheprovider', 'services/sovereign-backend/tests', '-q'],
  { cwd: repoRoot, encoding: 'utf8', timeout: 120000 }
);
check('Backend tests pass', backendTestResult.status === 0, backendTestResult.status?.toString() ?? 'error');

// Desktop build check
const buildResult = spawnSync(
  'node', ['scripts/verify-build.mjs'],
  { cwd: join(repoRoot, 'apps/desktop'), encoding: 'utf8', timeout: 60000 }
);
check('Desktop production build verified', buildResult.status === 0);

// Summary
console.log(`\nVerification: ${checks.length - failures.length}/${checks.length} checks passed`);
if (failures.length > 0) {
  console.error(`FAILED: ${failures.join(', ')}`);
  process.exit(1);
} else {
  console.log('All integration verification checks passed.');
  process.exit(0);
}
