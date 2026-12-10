import { describe, expect, it } from 'vitest';
import { BenchmarkIpcChannels } from '../src/shared/benchmark-ipc-channels.js';
import {
  validateBenchmarkId,
  validateBenchmarkListQuery,
  validateBenchmarkSuite,
  validateCompareRunIds,
} from '../src/main/benchmarking/benchmark-validation.js';

describe('Step 37 Benchmark Contracts and IPC Validation', () => {
  it('defines all 9 typed benchmark IPC channels', () => {
    expect(Object.keys(BenchmarkIpcChannels)).toHaveLength(9);
    expect(BenchmarkIpcChannels.LIST_SUITES).toBe('sovereign:benchmarks:list-suites');
    expect(BenchmarkIpcChannels.START).toBe('sovereign:benchmarks:start');
    expect(BenchmarkIpcChannels.COMPARE).toBe('sovereign:benchmarks:compare');
  });

  it('validates benchmark suite names strictly', () => {
    expect(validateBenchmarkSuite('quick')).toBe('quick');
    expect(validateBenchmarkSuite('standard')).toBe('standard');
    expect(validateBenchmarkSuite('extended')).toBe('extended');
    expect(validateBenchmarkSuite('unlimited')).toBeNull();
    expect(validateBenchmarkSuite(123)).toBeNull();
  });

  it('validates IDs and rejects path traversal or SQL injection', () => {
    expect(validateBenchmarkId('prof-1')).toBe('prof-1');
    expect(validateBenchmarkId('550e8400-e29b-41d4-a716-446655440000')).toBe(
      '550e8400-e29b-41d4-a716-446655440000',
    );
    expect(validateBenchmarkId('../etc/passwd')).toBeNull();
    expect(validateBenchmarkId("'; DROP TABLE")).toBeNull();
  });

  it('validates list queries and comparison run IDs', () => {
    expect(validateBenchmarkListQuery({ benchmark_suite: 'quick', limit: 25 })).toEqual({
      benchmark_suite: 'quick',
      limit: 25,
    });
    expect(validateBenchmarkListQuery({ limit: 500 })).toBeNull();
    expect(validateCompareRunIds(['run-1', 'run-2'])).toEqual(['run-1', 'run-2']);
    expect(validateCompareRunIds(['run-1'])).toBeNull();
  });
});
