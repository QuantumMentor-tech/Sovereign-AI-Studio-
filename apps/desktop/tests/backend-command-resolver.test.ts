/**
 * backend-command-resolver.test.ts — Step 20
 */
import { describe, it, expect } from 'vitest';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  resolveBackendCommand,
  isBackendLaunchPlan,
  isBackendUnavailable,
} from '../src/main/backend/backend-command-resolver.js';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
// The real repo root is two levels up from apps/desktop/tests/
const REAL_REPO_ROOT = resolve(__dirname, '../../..');

describe('Backend command resolver', () => {
  it('returns a development launch plan for the real repo root', () => {
    const result = resolveBackendCommand(REAL_REPO_ROOT);
    expect(isBackendLaunchPlan(result)).toBe(true);
    if (isBackendLaunchPlan(result)) {
      expect(result.mode).toBe('development-uv');
      expect(result.executable).toBe('uv');
      expect(result.args).toContain('run');
      expect(result.args).toContain('python');
      expect(result.args).toContain('-m');
      expect(result.args).toContain('sovereign_backend');
      expect(result.args).toContain('serve');
      expect(result.workingDirectory).toBe(REAL_REPO_ROOT);
    }
  });

  it('returns repository-root-not-found for a non-repo directory', () => {
    const result = resolveBackendCommand('/tmp/not-a-repo-1234');
    expect(isBackendUnavailable(result)).toBe(true);
  });

  it('does not include token in launch plan args', () => {
    const result = resolveBackendCommand(REAL_REPO_ROOT);
    if (isBackendLaunchPlan(result)) {
      const argsString = result.args.join(' ');
      expect(argsString).not.toMatch(/token/i);
      expect(argsString).not.toMatch(/auth/i);
    }
  });

  it('uses uv executable (fixed, not user-controlled)', () => {
    const result = resolveBackendCommand(REAL_REPO_ROOT);
    if (isBackendLaunchPlan(result)) {
      expect(result.executable).toBe('uv');
    }
  });
});
