import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const vitestPath = fileURLToPath(new URL('../node_modules/vitest/vitest.mjs', import.meta.url));
const result = spawnSync(
  process.execPath,
  [vitestPath, 'run', 'tests/backend-process-integration.test.ts'],
  {
    cwd: fileURLToPath(new URL('..', import.meta.url)),
    env: { ...process.env, RUN_BACKEND_INTEGRATION: 'true' },
    stdio: 'inherit',
  },
);

if (result.error) throw result.error;
process.exit(result.status ?? 1);