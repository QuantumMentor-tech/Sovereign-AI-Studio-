/**
 * Backend environment database injection — Step 25.
 */
import { describe, it, expect } from 'vitest';
import { buildBackendChildEnv } from '../src/main/backend/backend-environment.js';

describe('buildBackendChildEnv with data dir', () => {
  it('injects SOVEREIGN_BACKEND_DATA_DIR when provided', () => {
    const env = buildBackendChildEnv({
      token: 'test-token-32-chars-minimum-length',
      dataDir: '/trusted/sovereign-data',
    });
    expect(env['SOVEREIGN_BACKEND_DATA_DIR']).toBe('/trusted/sovereign-data');
  });

  it('does not inject DATA_DIR when not provided', () => {
    const env = buildBackendChildEnv({
      token: 'test-token-32-chars-minimum-length',
    });
    expect(env['SOVEREIGN_BACKEND_DATA_DIR']).toBeUndefined();
  });

  it('does not include empty data dir', () => {
    const env = buildBackendChildEnv({
      token: 'test-token-32-chars-minimum-length',
      dataDir: '',
    });
    expect(env['SOVEREIGN_BACKEND_DATA_DIR']).toBeUndefined();
  });

  it('data dir is never in AUTH_TOKEN position', () => {
    const env = buildBackendChildEnv({
      token: 'test-token-32-chars-minimum-length',
      dataDir: '/test/path',
    });
    expect(env['SOVEREIGN_BACKEND_AUTH_TOKEN']).not.toContain('/test/path');
    expect(env['SOVEREIGN_BACKEND_DATA_DIR']).toBe('/test/path');
  });
});
