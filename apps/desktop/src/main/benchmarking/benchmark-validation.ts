/**
 * Validation helpers for benchmark IPC inputs — Step 37.
 * Rejects arbitrary prompts, scripts, paths, or SQL expressions.
 */
import type { BenchmarkListQuery, BenchmarkRunState, BenchmarkSuiteId } from '../../shared/benchmark-contracts.js';

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SAFE_ID_RE = /^[a-zA-Z0-9._-]{1,128}$/;

const VALID_SUITES = new Set<BenchmarkSuiteId>(['quick', 'standard', 'extended']);
const VALID_STATES = new Set<BenchmarkRunState>([
  'queued',
  'preparing',
  'warming-up',
  'running',
  'cancelling',
  'completed',
  'cancelled',
  'failed',
  'timed-out',
]);

export function validateBenchmarkId(raw: unknown): string | null {
  if (typeof raw !== 'string') return null;
  const trimmed = raw.trim();
  if (!UUID_RE.test(trimmed) && !SAFE_ID_RE.test(trimmed)) return null;
  return trimmed;
}

export function validateBenchmarkSuite(raw: unknown): BenchmarkSuiteId | null {
  if (typeof raw !== 'string') return null;
  return VALID_SUITES.has(raw as BenchmarkSuiteId) ? (raw as BenchmarkSuiteId) : null;
}

export function validateBenchmarkListQuery(raw: unknown): BenchmarkListQuery | null {
  if (raw === undefined || raw === null) return {};
  if (typeof raw !== 'object' || Array.isArray(raw)) return null;
  const obj = raw as Record<string, unknown>;
  const out: BenchmarkListQuery = {};

  if (obj.model_id !== undefined) {
    const id = validateBenchmarkId(obj.model_id);
    if (!id) return null;
    out.model_id = id;
  }
  if (obj.model_profile_id !== undefined) {
    const id = validateBenchmarkId(obj.model_profile_id);
    if (!id) return null;
    out.model_profile_id = id;
  }
  if (obj.benchmark_suite !== undefined) {
    const suite = validateBenchmarkSuite(obj.benchmark_suite);
    if (!suite) return null;
    out.benchmark_suite = suite;
  }
  if (obj.state !== undefined) {
    if (typeof obj.state !== 'string' || !VALID_STATES.has(obj.state as BenchmarkRunState)) {
      return null;
    }
    out.state = obj.state as BenchmarkRunState;
  }
  if (obj.runtime_adapter_id !== undefined) {
    const id = validateBenchmarkId(obj.runtime_adapter_id);
    if (!id) return null;
    out.runtime_adapter_id = id;
  }
  if (obj.limit !== undefined) {
    if (typeof obj.limit !== 'number' || !Number.isInteger(obj.limit) || obj.limit < 1 || obj.limit > 100) {
      return null;
    }
    out.limit = obj.limit;
  }
  if (obj.offset !== undefined) {
    if (typeof obj.offset !== 'number' || !Number.isInteger(obj.offset) || obj.offset < 0) {
      return null;
    }
    out.offset = obj.offset;
  }
  return out;
}

export function validateCompareRunIds(raw: unknown): string[] | null {
  if (!Array.isArray(raw) || raw.length < 2 || raw.length > 10) return null;
  const ids: string[] = [];
  for (const item of raw) {
    const id = validateBenchmarkId(item);
    if (!id) return null;
    ids.push(id);
  }
  return ids;
}
