/**
 * Error contracts — Step 24.
 */
import { describe, it, expect } from 'vitest';
import {
  getSafeErrorCategory, isSafeErrorRetryable, makeSafeError,
} from '../src/shared/error-contracts.js';

describe('getSafeErrorCategory', () => {
  it('authentication_failed → authentication', () => {
    expect(getSafeErrorCategory('authentication_failed')).toBe('authentication');
  });
  it('job_queue_full → capacity', () => {
    expect(getSafeErrorCategory('job_queue_full')).toBe('capacity');
  });
  it('unknown code → internal', () => {
    expect(getSafeErrorCategory('unknown_xyz')).toBe('internal');
  });
});

describe('isSafeErrorRetryable', () => {
  it('job_queue_full is retryable', () => {
    expect(isSafeErrorRetryable('job_queue_full')).toBe(true);
  });
  it('backend_request_timeout is retryable', () => {
    expect(isSafeErrorRetryable('backend_request_timeout')).toBe(true);
  });
  it('authentication_failed is not retryable', () => {
    expect(isSafeErrorRetryable('authentication_failed')).toBe(false);
  });
  it('job_not_found is not retryable', () => {
    expect(isSafeErrorRetryable('job_not_found')).toBe(false);
  });
});

describe('makeSafeError', () => {
  it('builds a SafeError with all required fields', () => {
    const err = makeSafeError('job_queue_full', 'Queue full');
    expect(err.code).toBe('job_queue_full');
    expect(err.category).toBe('capacity');
    expect(err.retryable).toBe(true);
    expect(typeof err.message).toBe('string');
  });
  it('includes correlation_id when provided', () => {
    const err = makeSafeError('job_not_found', 'Not found', { correlation_id: 'corr-1' });
    expect(err.correlation_id).toBe('corr-1');
  });
});
