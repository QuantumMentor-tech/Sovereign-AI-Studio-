/**
 * Backend token generation — Electron main only.
 * Generates a fresh cryptographically secure token for every backend launch.
 * Never exported to preload or renderer modules.
 */
import { randomBytes } from 'node:crypto';

/** Expected token length after base64url encoding 48 bytes. */
export const EXPECTED_TOKEN_LENGTH = 64;

/**
 * Generate a fresh backend authentication token.
 * Uses 48 random bytes → 64-character base64url string (no +, /, or = padding).
 * 48 bytes = 384 bits of entropy.
 * JavaScript strings cannot be securely zeroed; token clearing is best-effort reference removal.
 */
export function generateBackendToken(): string {
  const token = randomBytes(48).toString('base64url');
  if (token.length !== EXPECTED_TOKEN_LENGTH) {
    throw new Error(
      `[backend-token] Generated token has unexpected length: ${token.length} (expected ${EXPECTED_TOKEN_LENGTH})`
    );
  }
  return token;
}

/** Validate that a token string meets minimum requirements (for tests). */
export function isValidBackendToken(token: string): boolean {
  if (typeof token !== 'string') return false;
  if (token.length !== EXPECTED_TOKEN_LENGTH) return false;
  // base64url: only A-Z, a-z, 0-9, -, _
  return /^[A-Za-z0-9_-]+$/.test(token);
}
