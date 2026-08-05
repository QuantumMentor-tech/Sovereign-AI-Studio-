/**
 * backend-token.test.ts — Step 20
 * Token generation tests.
 */
import { describe, it, expect } from 'vitest';
import { generateBackendToken, isValidBackendToken, EXPECTED_TOKEN_LENGTH } from '../src/main/backend/backend-token.js';

describe('Backend token generation', () => {
  it('generates a token of the expected length (64 chars)', () => {
    const token = generateBackendToken();
    expect(token.length).toBe(EXPECTED_TOKEN_LENGTH);
    expect(token.length).toBe(64);
  });

  it('uses only base64url-safe characters', () => {
    const token = generateBackendToken();
    expect(/^[A-Za-z0-9_-]+$/.test(token)).toBe(true);
    expect(token).not.toContain('+');
    expect(token).not.toContain('/');
    expect(token).not.toContain('=');
  });

  it('generates different tokens on each call', () => {
    const tokens = new Set(Array.from({ length: 10 }, () => generateBackendToken()));
    expect(tokens.size).toBe(10);
  });

  it('token is not empty', () => {
    expect(generateBackendToken()).not.toBe('');
  });

  it('isValidBackendToken validates length and charset', () => {
    const token = generateBackendToken();
    expect(isValidBackendToken(token)).toBe(true);
    expect(isValidBackendToken('')).toBe(false);
    expect(isValidBackendToken('short')).toBe(false);
    expect(isValidBackendToken('x'.repeat(64))).toBe(true);
    expect(isValidBackendToken('has spaces ' + 'x'.repeat(53))).toBe(false);
  });
});
