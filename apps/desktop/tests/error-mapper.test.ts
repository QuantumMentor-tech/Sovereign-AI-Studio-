/**
 * Error mapper — Step 24.
 */
import { describe, it, expect } from 'vitest';
import { mapToSafeError, getSafeMessage } from '../src/main/observability/error-mapper.js';

describe('mapToSafeError', () => {
  it('maps known Error to SafeError', () => {
    const err = mapToSafeError(new Error('backend_request_timeout'));
    expect(err.code).toBe('backend_request_timeout');
    expect(err.retryable).toBe(true);
  });

  it('maps string to SafeError', () => {
    const err = mapToSafeError('authentication_failed');
    expect(err.code).toBe('authentication_failed');
    expect(err.category).toBe('authentication');
  });

  it('unknown error code has safe message', () => {
    const err = mapToSafeError(new Error('totally_unknown_code'));
    expect(typeof err.message).toBe('string');
    expect(err.message.length).toBeGreaterThan(0);
  });

  it('null error has safe message', () => {
    const err = mapToSafeError(null);
    expect(typeof err.message).toBe('string');
  });

  it('never exposes stack trace', () => {
    const err = mapToSafeError(new Error('test_error'));
    const str = JSON.stringify(err);
    expect(str).not.toContain('at ');
    expect(str).not.toContain('.ts:');
    expect(str).not.toContain('.js:');
  });

  it('includes correlation_id when provided', () => {
    const err = mapToSafeError(new Error('job_not_found'), { correlation_id: 'corr-test' });
    expect(err.correlation_id).toBe('corr-test');
  });
});

describe('getSafeMessage', () => {
  it('returns known message for job_queue_full', () => {
    expect(getSafeMessage('job_queue_full')).toContain('queue');
  });
  it('returns fallback for unknown code', () => {
    expect(getSafeMessage('xyz_unknown')).toBe('An unexpected error occurred.');
  });
});
