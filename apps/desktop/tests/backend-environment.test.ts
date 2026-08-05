/**
 * backend-environment.test.ts — Step 20
 * Child-environment sanitization tests.
 */
import { describe, it, expect } from 'vitest';
import { buildBackendChildEnv } from '../src/main/backend/backend-environment.js';

const FAKE_PARENT: NodeJS.ProcessEnv = {
  PATH: '/usr/bin:/usr/local/bin',
  TEMP: '/tmp',
  NODE_OPTIONS: '--max-old-space-size=4096',
  ELECTRON_RUN_AS_NODE: '1',
  PYTHONPATH: '/some/python/path',
  PYTHONHOME: '/usr/local',
  HTTP_PROXY: 'http://proxy.example.com:8080',
  HTTPS_PROXY: 'http://proxy.example.com:8080',
  ALL_PROXY: 'socks5://proxy.example.com:1080',
  SECRET_API_KEY: 'should-not-be-forwarded',
  SOVEREIGN_BACKEND_AUTH_TOKEN: 'old-token-should-be-overwritten',
};

describe('Backend child environment', () => {
  it('returns a fresh object (not parent reference)', () => {
    const env = buildBackendChildEnv({ token: 'a'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env).not.toBe(FAKE_PARENT);
  });

  it('does not mutate the parent environment', () => {
    const parentCopy = { ...FAKE_PARENT };
    buildBackendChildEnv({ token: 'a'.repeat(64), parentEnv: FAKE_PARENT });
    expect(FAKE_PARENT).toEqual(parentCopy);
  });

  it('adds the auth token', () => {
    const token = 'b'.repeat(64);
    const env = buildBackendChildEnv({ token, parentEnv: FAKE_PARENT });
    expect(env['SOVEREIGN_BACKEND_AUTH_TOKEN']).toBe(token);
  });

  it('sets host to 127.0.0.1', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['SOVEREIGN_BACKEND_HOST']).toBe('127.0.0.1');
  });

  it('sets port to 0 (ephemeral)', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['SOVEREIGN_BACKEND_PORT']).toBe('0');
  });

  it('disables API docs', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['SOVEREIGN_BACKEND_ENABLE_API_DOCS']).toBe('false');
  });

  it('removes proxy variables', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['HTTP_PROXY']).toBeUndefined();
    expect(env['HTTPS_PROXY']).toBeUndefined();
    expect(env['ALL_PROXY']).toBeUndefined();
  });

  it('removes Node.js variables', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['NODE_OPTIONS']).toBeUndefined();
    expect(env['ELECTRON_RUN_AS_NODE']).toBeUndefined();
  });

  it('removes Python interpreter variables', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['PYTHONPATH']).toBeUndefined();
    expect(env['PYTHONHOME']).toBeUndefined();
  });

  it('does not forward unrelated secrets', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['SECRET_API_KEY']).toBeUndefined();
  });

  it('preserves PATH from parent', () => {
    const env = buildBackendChildEnv({ token: 'x'.repeat(64), parentEnv: FAKE_PARENT });
    expect(env['PATH']).toBe('/usr/bin:/usr/local/bin');
  });
});
