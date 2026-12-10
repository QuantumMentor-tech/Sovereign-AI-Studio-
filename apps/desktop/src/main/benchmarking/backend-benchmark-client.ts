/**
 * Electron-main HTTP client for local benchmarking APIs — Step 37.
 * Backend token remains Electron-main-only.
 */
import type {
  BenchmarkComparisonResponse,
  BenchmarkListQuery,
  BenchmarkRunDetailResponse,
  BenchmarkRunRecord,
  BenchmarkStartResponse,
  BenchmarkSuiteDefinition,
  BenchmarkSuiteId,
  ProfileBenchmarkSummary,
  RefreshedResourceEstimateResponse,
  ResourceCalibrationRecord,
} from '../../shared/benchmark-contracts.js';

export interface BackendConnectionConfig {
  port: number;
  token: string;
}

export class BackendBenchmarkClient {
  private readonly baseUrl: string;
  private readonly token: string;

  constructor(config: BackendConnectionConfig) {
    this.baseUrl = `http://127.0.0.1:${config.port}`;
    this.token = config.token;
  }

  private async request<T>(method: string, path: string, body?: unknown): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${this.token}`,
        ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
    if (!res.ok) {
      let msg = `http_${res.status}`;
      try {
        const errBody = (await res.json()) as { detail?: { message?: string } };
        if (errBody?.detail?.message) msg = errBody.detail.message;
      } catch {
        // Ignore parse failures
      }
      throw new Error(msg);
    }
    return (await res.json()) as T;
  }

  async listSuites(): Promise<{ suites: BenchmarkSuiteDefinition[] }> {
    return this.request('GET', '/api/v1/benchmark-suites');
  }

  async startBenchmark(profileId: string, suite: BenchmarkSuiteId): Promise<BenchmarkStartResponse> {
    return this.request('POST', `/api/v1/model-profiles/${encodeURIComponent(profileId)}/benchmarks`, {
      suite,
    });
  }

  async listRuns(query: BenchmarkListQuery = {}): Promise<{ runs: BenchmarkRunRecord[]; count: number }> {
    const params = new URLSearchParams();
    if (query.model_id) params.set('model_id', query.model_id);
    if (query.model_profile_id) params.set('model_profile_id', query.model_profile_id);
    if (query.benchmark_suite) params.set('benchmark_suite', query.benchmark_suite);
    if (query.state) params.set('state', query.state);
    if (query.runtime_adapter_id) params.set('runtime_adapter_id', query.runtime_adapter_id);
    if (query.limit !== undefined) params.set('limit', String(query.limit));
    if (query.offset !== undefined) params.set('offset', String(query.offset));
    const qs = params.toString();
    return this.request('GET', `/api/v1/benchmarks${qs ? `?${qs}` : ''}`);
  }

  async getRun(runId: string): Promise<BenchmarkRunDetailResponse> {
    return this.request('GET', `/api/v1/benchmarks/${encodeURIComponent(runId)}`);
  }

  async cancelRun(runId: string): Promise<{ benchmark_run: BenchmarkRunRecord }> {
    return this.request('POST', `/api/v1/benchmarks/${encodeURIComponent(runId)}/cancel`);
  }

  async getProfileSummary(profileId: string): Promise<ProfileBenchmarkSummary> {
    return this.request(
      'GET',
      `/api/v1/model-profiles/${encodeURIComponent(profileId)}/benchmark-summary`,
    );
  }

  async getCalibrations(
    profileId: string,
  ): Promise<{ model_profile_id: string; calibrations: ResourceCalibrationRecord[] }> {
    return this.request(
      'GET',
      `/api/v1/model-profiles/${encodeURIComponent(profileId)}/resource-calibrations`,
    );
  }

  async refreshEstimate(profileId: string): Promise<RefreshedResourceEstimateResponse> {
    return this.request(
      'POST',
      `/api/v1/model-profiles/${encodeURIComponent(profileId)}/resource-estimate/refresh`,
    );
  }

  async compareRuns(
    benchmarkRunIds: string[],
    allowVariantComparison = false,
  ): Promise<BenchmarkComparisonResponse> {
    return this.request('POST', '/api/v1/benchmarks/compare', {
      benchmark_run_ids: benchmarkRunIds,
      allow_variant_comparison: allowVariantComparison,
    });
  }
}
