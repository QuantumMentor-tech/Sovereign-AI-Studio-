/**
 * backend-secret-leak.test.ts — Step 20
 * Verifies tokens never appear in IPC payloads, renderer code, or error messages.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

function readSrc(relPath: string): string {
  return readFileSync(join(repoRoot, relPath), 'utf8');
}

describe('Backend secret-leak contract', () => {
  it('preload does not expose the backend token', () => {
    const src = readSrc('apps/desktop/src/preload/preload.ts');
    expect(src).not.toContain('AUTH_TOKEN');
    expect(src).not.toContain('generateBackendToken');
    expect(src).not.toContain('backend-token');
  });

  it('preload does not expose host or port as values', () => {
    const src = readSrc('apps/desktop/src/preload/preload.ts');
    // Must not expose host/port getter directly
    expect(src).not.toContain('getHost');
    expect(src).not.toContain('getPort');
    expect(src).not.toContain('boundHost');
    expect(src).not.toContain('boundPort');
  });

  it('backend-ipc does not return token in payload', () => {
    const src = readSrc('apps/desktop/src/main/backend/backend-ipc.ts');
    expect(src).not.toContain('AUTH_TOKEN');
    expect(src).not.toContain('_token');
  });

  it('backend-status-store does not contain token field', () => {
    const src = readSrc('apps/desktop/src/main/backend/backend-status-store.ts');
    expect(src).not.toContain('auth_token');
    expect(src).not.toContain('AUTH_TOKEN');
  });

  it('backend-contracts does not expose token field', () => {
    const src = readSrc('apps/desktop/src/shared/backend-contracts.ts');
    // Must not have a named field for auth token
    expect(src).not.toMatch(/readonly\s+authToken/);
    expect(src).not.toMatch(/readonly\s+token:/);
    expect(src).not.toMatch(/auth_token:/);
    // The word 'token' may appear in comments — that's acceptable
  });

  it('backend-contracts does not expose host or port', () => {
    const src = readSrc('apps/desktop/src/shared/backend-contracts.ts');
    // These fields should not be in the renderer-facing contract type
    expect(src).not.toContain('boundHost');
    expect(src).not.toContain('boundPort');
  });

  it('backend-errors does not include token in safe messages', () => {
    const src = readSrc('apps/desktop/src/main/backend/backend-errors.ts');
    expect(src).not.toContain('Bearer ');
    expect(src).not.toContain('AUTH_TOKEN=');
  });

  it('backend-logging explicitly mentions no-token policy', () => {
    const src = readSrc('apps/desktop/src/main/backend/backend-logging.ts');
    // The logging module should redact auth headers
    expect(src).toContain('REDACTED');
    expect(src).toContain('Bearer');
  });

  it('renderer backend-context does not call fetch or XMLHttpRequest', () => {
    const src = readSrc('apps/desktop/src/renderer/backend/backend-context.tsx');
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('XMLHttpRequest');
    expect(src).not.toContain('127.0.0.1');
    expect(src).not.toContain('Authorization');
  });
});
