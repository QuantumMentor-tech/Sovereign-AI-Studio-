/**
 * Backend launch command resolver — Step 20.
 * Determines the fixed development launch command.
 * Never accepts renderer input. Never accepts arbitrary executable overrides.
 * Returns unavailable when the repository structure cannot be confirmed.
 */
import { existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));

/** Required repository marker files to confirm valid repo root. */
const REPO_MARKERS = [
  'services/sovereign-backend/pyproject.toml',
  'apps/desktop/package.json',
  'docs/sovereign/VISION_MANIFEST.json',
];

export type LaunchMode = 'development-uv';
export type UnavailableReason = 'packaged-backend-unavailable' | 'repository-root-not-found';

export interface BackendLaunchPlan {
  readonly mode: LaunchMode;
  readonly executable: string;
  readonly args: readonly string[];
  readonly workingDirectory: string;
}

export interface BackendUnavailable {
  readonly mode: UnavailableReason;
}

export type BackendCommandResult = BackendLaunchPlan | BackendUnavailable;

export function isBackendLaunchPlan(r: BackendCommandResult): r is BackendLaunchPlan {
  return (r as BackendLaunchPlan).mode === 'development-uv';
}

export function isBackendUnavailable(r: BackendCommandResult): r is BackendUnavailable {
  return (r as BackendUnavailable).mode === 'packaged-backend-unavailable' ||
         (r as BackendUnavailable).mode === 'repository-root-not-found';
}

/**
 * Locate the repository root by checking for known markers.
 * Searches from the current __dirname upward, bounded to 10 levels.
 */
function findRepoRoot(): string | null {
  // Start from the dist/main directory and work upward
  let dir = resolve(__dirname);
  for (let i = 0; i < 12; i++) {
    const allPresent = REPO_MARKERS.every(m => existsSync(join(dir, m)));
    if (allPresent) return dir;
    const parent = resolve(dir, '..');
    if (parent === dir) break; // reached filesystem root
    dir = parent;
  }
  return null;
}

/**
 * Resolve the backend launch command for the current context.
 * In Step 20 we support development-uv mode only.
 * Packaged mode returns unavailable.
 */
export function resolveBackendCommand(
  /** Injected for test purposes only */
  overrideRepoRoot?: string,
): BackendCommandResult {
  const repoRoot = overrideRepoRoot ?? findRepoRoot();

  if (repoRoot === null) {
    return { mode: 'repository-root-not-found' };
  }

  // Verify backend source exists
  const backendSrc = join(repoRoot, 'services', 'sovereign-backend', 'src');
  if (!existsSync(backendSrc)) {
    return { mode: 'repository-root-not-found' };
  }

  // Fixed development launch plan — no token in args, no user control
  return {
    mode: 'development-uv',
    executable: 'uv',
    args: ['run', '--project', 'services/sovereign-backend', 'python', '-m', 'sovereign_backend', 'serve'],
    workingDirectory: repoRoot,
  };
}
