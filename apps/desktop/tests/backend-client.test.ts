/**
 * backend-client.test.ts — Step 20
 * Tests for the main-process backend client source contracts.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

describe('Backend client source contract', () => {
  it('client source uses fixed host 127.0.0.1', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    expect(src).toContain("'127.0.0.1'");
    expect(src).not.toContain('hostname: port');
  });

  it('client source has MAX_RESPONSE_BYTES limit', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    expect(src).toContain('MAX_RESPONSE_BYTES');
  });

  it('client source has timeout handling', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    expect(src).toContain('setTimeout');
    expect(src).toContain('backend_request_timeout');
  });

  it('client source uses Bearer token authentication', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    expect(src).toContain('Bearer');
    expect(src).toContain('Authorization');
  });

  it('client source uses node:http (not fetch)', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    expect(src).toContain("from 'node:http'");
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('XMLHttpRequest');
  });

  it('client maps 401 to authentication_failed', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    expect(src).toContain('backend_authentication_failed');
  });

  it('client does not expose token in error messages', () => {
    const src = readFileSync(join(repoRoot, 'apps/desktop/src/main/backend/backend-client.ts'), 'utf8');
    // Token variable is _token, error messages should not reference it
    const errorMatches = src.match(/new Error\([^)]*this\._token[^)]*\)/g);
    expect(errorMatches).toBeNull();
  });
});
