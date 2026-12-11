/**
 * Electron-main HTTP client for Phase 8 Step 44 Task Routing APIs.
 */
import type { TaskRequestCreateInput, TaskRequestRecord } from '../../shared/task-request-contracts.js';
import type { TaskClassificationRecord } from '../../shared/intent-classification-contracts.js';
import type { RoutingDecisionRecord } from '../../shared/task-routing-contracts.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';

export interface RoutingBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendTaskRoutingClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<RoutingBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) {
      return { ok: false, error: 'Backend is not ready.' };
    }
    try {
      const res = await fetch(`http://127.0.0.1:${cfg.port}${path}`, {
        ...init,
        headers: {
          Authorization: `Bearer ${cfg.token}`,
          ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
          ...(init?.headers ?? {}),
        },
      });
      if (!res.ok) {
        const text = await res.text().catch(() => '');
        return { ok: false, error: text || `Request failed (${res.status})` };
      }
      const data = (await res.json()) as T;
      return { ok: true, data };
    } catch (err) {
      return {
        ok: false,
        error: err instanceof Error ? err.message : 'Task routing request failed.',
      };
    }
  }

  createTaskRequest(input: TaskRequestCreateInput) {
    return this.requestJson<{ task_request: TaskRequestRecord }>('/api/v1/task-requests', {
      method: 'POST',
      body: JSON.stringify(input),
    });
  }

  listTaskRequests(query?: { project_id?: string; status?: string; limit?: number }) {
    const params = new URLSearchParams();
    if (query?.project_id) params.set('project_id', query.project_id);
    if (query?.status) params.set('status', query.status);
    if (typeof query?.limit === 'number') params.set('limit', String(query.limit));
    const qs = params.toString() ? `?${params.toString()}` : '';
    return this.requestJson<{ items: TaskRequestRecord[] }>(`/api/v1/task-requests${qs}`);
  }

  getTaskRequest(id: string) {
    return this.requestJson<{ task_request: TaskRequestRecord }>(
      `/api/v1/task-requests/${encodeURIComponent(id)}`
    );
  }

  classifyTask(id: string) {
    return this.requestJson<{ classification: TaskClassificationRecord }>(
      `/api/v1/task-requests/${encodeURIComponent(id)}/classify`,
      { method: 'POST' }
    );
  }

  routeTask(id: string) {
    return this.requestJson<{ routing_decision: RoutingDecisionRecord }>(
      `/api/v1/task-requests/${encodeURIComponent(id)}/route`,
      { method: 'POST' }
    );
  }

  getDecision(id: string) {
    return this.requestJson<{ routing_decision: RoutingDecisionRecord }>(
      `/api/v1/routing-decisions/${encodeURIComponent(id)}`
    );
  }

  approveDecision(id: string, expectedRevision: number) {
    return this.requestJson<{ routing_decision: RoutingDecisionRecord }>(
      `/api/v1/routing-decisions/${encodeURIComponent(id)}/approve`,
      {
        method: 'POST',
        body: JSON.stringify({ expected_revision: expectedRevision }),
      }
    );
  }

  rejectDecision(id: string, expectedRevision: number) {
    return this.requestJson<{ routing_decision: RoutingDecisionRecord }>(
      `/api/v1/routing-decisions/${encodeURIComponent(id)}/reject`,
      {
        method: 'POST',
        body: JSON.stringify({ expected_revision: expectedRevision }),
      }
    );
  }

  refreshDecision(id: string) {
    return this.requestJson<{ routing_decision: RoutingDecisionRecord }>(
      `/api/v1/routing-decisions/${encodeURIComponent(id)}/refresh`,
      { method: 'POST' }
    );
  }
}
