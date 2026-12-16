import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';

export interface EvaluationBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendEvaluationClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<EvaluationBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: 'Backend is not ready.' };
    const headers: Record<string, string> = {
      Authorization: `Bearer ${cfg.token}`,
      'Content-Type': 'application/json',
    };
    const resp = await fetch(`${cfg.baseUrl}${path}`, {
      ...init,
      headers: {
        ...headers,
        ...(init?.headers as Record<string, string> | undefined),
      },
    });
    const text = await resp.text();
    let parsed: unknown = null;
    try {
      parsed = text ? JSON.parse(text) : null;
    } catch {
      parsed = null;
    }
    if (!resp.ok) {
      const detail =
        parsed && typeof parsed === 'object' && 'detail' in parsed
          ? String((parsed as { detail: unknown }).detail)
          : `HTTP ${resp.status}`;
      return { ok: false, error: detail };
    }
    return { ok: true, data: parsed as T };
  }

  listSuites(): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/suites');
  }

  createSuite(body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/suites', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  listCases(query?: { suite_id?: string; expected_agent?: string; include_holdout?: boolean }): Promise<EvaluationBridgeResult<unknown>> {
    const params = new URLSearchParams();
    if (query?.suite_id) params.set('suite_id', query.suite_id);
    if (query?.expected_agent) params.set('expected_agent', query.expected_agent);
    if (query?.include_holdout !== undefined) {
      params.set('include_holdout', String(query.include_holdout));
    }
    const qs = params.toString();
    return this.requestJson(`/api/v1/evaluation/cases${qs ? `?${qs}` : ''}`);
  }

  createCase(body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/cases', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  startRun(body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/runs', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  listRuns(suiteId?: string): Promise<EvaluationBridgeResult<unknown>> {
    const qs = suiteId ? `?suite_id=${encodeURIComponent(suiteId)}` : '';
    return this.requestJson(`/api/v1/evaluation/runs${qs}`);
  }

  getRun(runId: string): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/runs/${encodeURIComponent(runId)}`);
  }

  cancelRun(runId: string): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/runs/${encodeURIComponent(runId)}/cancel`, {
      method: 'POST',
      body: '{}',
    });
  }

  getRoutingMatrix(runId: string): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/runs/${encodeURIComponent(runId)}/routing-matrix`);
  }

  getCapabilityMatrix(): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/capabilities/matrix');
  }

  listFindings(query?: { run_id?: string; severity?: string; status?: string }): Promise<EvaluationBridgeResult<unknown>> {
    const params = new URLSearchParams();
    if (query?.run_id) params.set('run_id', query.run_id);
    if (query?.severity) params.set('severity', query.severity);
    if (query?.status) params.set('status', query.status);
    const qs = params.toString();
    return this.requestJson(`/api/v1/evaluation/findings${qs ? `?${qs}` : ''}`);
  }

  reviewFinding(findingId: string, body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/findings/${encodeURIComponent(findingId)}/review`, {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  waiveFinding(findingId: string, body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/findings/${encodeURIComponent(findingId)}/waive`, {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  listGates(runId?: string): Promise<EvaluationBridgeResult<unknown>> {
    const qs = runId ? `?run_id=${encodeURIComponent(runId)}` : '';
    return this.requestJson(`/api/v1/evaluation/gates${qs}`);
  }

  listComparisons(suiteId?: string): Promise<EvaluationBridgeResult<unknown>> {
    const qs = suiteId ? `?suite_id=${encodeURIComponent(suiteId)}` : '';
    return this.requestJson(`/api/v1/evaluation/model-comparisons${qs}`);
  }

  createComparison(body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/model-comparisons', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  getReport(runId: string): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/reports/${encodeURIComponent(runId)}`);
  }

  exportReport(runId: string, outputPath: string): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson(`/api/v1/evaluation/reports/${encodeURIComponent(runId)}/export`, {
      method: 'POST',
      body: JSON.stringify({ output_path: outputPath }),
    });
  }

  getMvpReadiness(): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/mvp-readiness');
  }

  assessMvp(body: Record<string, unknown>): Promise<EvaluationBridgeResult<unknown>> {
    return this.requestJson('/api/v1/evaluation/mvp-readiness/assess', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }
}
