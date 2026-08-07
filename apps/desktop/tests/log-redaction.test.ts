/**
 * Log redaction — Step 24.
 */
import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import {
  redactObject, redactString, isSensitiveKey,
  registerActiveToken, clearActiveTokens, REDACTED,
} from '../src/main/observability/log-redaction.js';

beforeEach(() => clearActiveTokens());
afterEach(() => clearActiveTokens());

describe('isSensitiveKey', () => {
  it('detects token', () => expect(isSensitiveKey('token')).toBe(true));
  it('detects authorization', () => expect(isSensitiveKey('authorization')).toBe(true));
  it('detects password', () => expect(isSensitiveKey('password')).toBe(true));
  it('is case-insensitive', () => expect(isSensitiveKey('TOKEN')).toBe(true));
  it('safe key not detected', () => expect(isSensitiveKey('message')).toBe(false));
});

describe('redactObject', () => {
  it('redacts sensitive keys', () => {
    const r = redactObject({ token: 'abc', message: 'hello' }) as Record<string, unknown>;
    expect(r['token']).toBe(REDACTED);
    expect(r['message']).toBe('hello');
  });

  it('handles nested objects', () => {
    const r = redactObject({ nested: { password: 'pw', safe: 'ok' } }) as any;
    expect(r.nested.password).toBe(REDACTED);
    expect(r.nested.safe).toBe('ok');
  });

  it('handles arrays', () => {
    const r = redactObject([{ secret: 'x' }, { safe: 'y' }]) as any[];
    expect(r[0].secret).toBe(REDACTED);
    expect(r[1].safe).toBe('y');
  });

  it('passthrough for non-object', () => {
    expect(redactObject(42)).toBe(42);
    expect(redactObject(null)).toBe(null);
  });
});

describe('active token scanning', () => {
  it('redacts active token in string', () => {
    registerActiveToken('super-secret-bearer-token-value');
    const result = redactString('Request with super-secret-bearer-token-value here');
    expect(result).not.toContain('super-secret-bearer-token-value');
    expect(result).toContain(REDACTED);
  });

  it('ignores tokens under 16 chars', () => {
    registerActiveToken('short');
    const result = redactString('short value here');
    expect(result).toContain('short');
  });

  it('truncates strings over 512 chars', () => {
    const long = 'x'.repeat(600);
    const result = redactString(long);
    expect(result.length).toBeLessThan(600);
    expect(result).toContain('truncated');
  });
});
