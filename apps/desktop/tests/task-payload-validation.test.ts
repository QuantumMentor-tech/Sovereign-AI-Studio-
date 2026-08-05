/**
 * task-payload-validation.test.ts — Step 22
 */
import { describe, it, expect } from 'vitest';
import {
  validateSubmitRequest,
  validateJobId,
  validateListQuery,
} from '../src/main/jobs/job-payload-validation.js';

describe('Payload validation', () => {
  it('validateSubmitRequest accepts valid request', () => {
    const r = validateSubmitRequest({ task_type: 'test.task', task_version: '1.0', parameters: {} });
    expect(r.task_type).toBe('test.task');
  });

  it('validateSubmitRequest rejects missing task_type', () => {
    expect(() => validateSubmitRequest({ task_version: '1.0', parameters: {} })).toThrow();
  });

  it('validateSubmitRequest rejects task_type without dot', () => {
    expect(() => validateSubmitRequest({ task_type: 'notask', task_version: '1.0', parameters: {} })).toThrow();
  });

  it('validateJobId accepts valid UUID', () => {
    const id = '550e8400-e29b-41d4-a716-446655440000';
    expect(validateJobId(id)).toBe(id);
  });

  it('validateJobId rejects invalid UUID', () => {
    expect(() => validateJobId('not-a-uuid')).toThrow();
    expect(() => validateJobId(null)).toThrow();
  });

  it('validateListQuery defaults to 20', () => {
    const q = validateListQuery({});
    expect(q.limit).toBe(20);
  });

  it('validateListQuery clamps limit to 50', () => {
    const q = validateListQuery({ limit: 100 });
    expect(q.limit).toBe(50);
  });

  it('validateListQuery rejects invalid state', () => {
    expect(() => validateListQuery({ state: 'invalid' })).toThrow();
  });

  it('validateListQuery accepts valid state', () => {
    const q = validateListQuery({ state: 'queued' });
    expect(q.state).toBe('queued');
  });
});
