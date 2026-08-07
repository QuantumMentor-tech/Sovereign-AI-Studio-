/**
 * Correlation ID utilities — Step 24.
 */
import { describe, it, expect } from 'vitest';
import {
  generateCorrelationId, isValidCorrelationId, CORRELATION_ID_HEADER,
} from '../src/main/observability/correlation.js';

describe('generateCorrelationId', () => {
  it('returns a UUID v4 string', () => {
    const id = generateCorrelationId();
    expect(typeof id).toBe('string');
    expect(id).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i);
  });

  it('generates unique IDs', () => {
    const ids = new Set(Array.from({ length: 10 }, () => generateCorrelationId()));
    expect(ids.size).toBe(10);
  });
});

describe('isValidCorrelationId', () => {
  it('accepts valid UUID v4', () => {
    expect(isValidCorrelationId('550e8400-e29b-41d4-a716-446655440000')).toBe(true);
  });
  it('rejects non-UUID', () => {
    expect(isValidCorrelationId('not-a-uuid')).toBe(false);
  });
  it('rejects empty', () => {
    expect(isValidCorrelationId('')).toBe(false);
  });
  it('rejects null', () => {
    expect(isValidCorrelationId(null)).toBe(false);
  });
  it('rejects number', () => {
    expect(isValidCorrelationId(123)).toBe(false);
  });
});

describe('CORRELATION_ID_HEADER', () => {
  it('is X-Correlation-ID', () => {
    expect(CORRELATION_ID_HEADER).toBe('X-Correlation-ID');
  });
});
