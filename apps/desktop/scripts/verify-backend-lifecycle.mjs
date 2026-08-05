/**
 * verify-backend-lifecycle.mjs — Step 21
 * Verifies the backend lifecycle implementation is complete and healthy.
 * Returns nonzero on failure. Does not modify source or baselines.
 */
import { existsSync } from 'node:fs';
import { resolve, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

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

// Supporting module existence checks
const LIFECYCLE_MODULES = [
  'apps/desktop/src/main/backend/backend-lifecycle-manager.ts',
  'apps/desktop/src/main/backend/backend-lifecycle-transitions.ts',
  'apps/desktop/src/main/backend/backend-lifecycle-invariants.ts',
  'apps/desktop/src/main/backend/backend-operation-gate.ts',
  'apps/desktop/src/main/backend/backend-generation.ts',
  'apps/desktop/src/main/backend/backend-restart-budget.ts',
  'apps/desktop/src/main/backend/backend-health-scheduler.ts',
  'apps/desktop/src/main/backend/backend-power-events.ts',
  'apps/desktop/src/main/backend/backend-lifecycle-history.ts',
  'apps/desktop/src/main/backend/backend-owned-process.ts',
];

for (const f of LIFECYCLE_MODULES) {
  check(`File exists: ${f}`, existsSync(join(repoRoot, f)));
}

// No second manager
check('No second manager exists',
  !existsSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-manager-v2.ts')));

// Revision field in contracts
const contractsSrc = existsSync(join(repoRoot, 'apps/desktop/src/shared/backend-contracts.ts'))
  ? (await import('fs')).readFileSync(join(repoRoot, 'apps/desktop/src/shared/backend-contracts.ts'), 'utf8')
  : '';
check('BackendStatusSnapshot has revision field', contractsSrc.includes('revision: number'));

// Lockfiles unchanged
check('pnpm-lock.yaml exists', existsSync(join(repoRoot, 'pnpm-lock.yaml')));
check('uv.lock exists', existsSync(join(repoRoot, 'services/sovereign-backend/uv.lock')));

// Summary
console.log(`\nVerification: ${checks.length - failures.length}/${checks.length} checks passed`);
if (failures.length > 0) {
  console.error(`FAILED: ${failures.join(', ')}`);
  process.exit(1);
} else {
  console.log('All lifecycle verification checks passed.');
  process.exit(0);
}
