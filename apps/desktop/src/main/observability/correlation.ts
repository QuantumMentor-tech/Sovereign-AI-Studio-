/**
 * Correlation ID utilities for Electron main — Step 24.
 * Generated in main for user-initiated operations.
 * UUID v4 only. Never user-supplied text.
 */
import * as crypto from 'node:crypto';

export const CORRELATION_ID_HEADER = 'X-Correlation-ID';

const UUID4_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export function generateCorrelationId(): string {
  return crypto.randomUUID();
}

export function isValidCorrelationId(value: unknown): value is string {
  return typeof value === 'string' && UUID4_RE.test(value);
}
