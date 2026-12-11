/**
 * Electron-main HTTP client for Phase 8 Step 47 Model Selection APIs.
 */
import type { FallbackRouteRecord } from '../../shared/fallback-routing-contracts.js';
import type {
  CreateSelectionRequestInput,
  ModelSelectionDecisionRecord,
  ModelSelectionRequestRecord,
  SelectionCandidateRecord,
} from '../../shared/model-selection-contracts.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';

export interface SelectionBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendModelSelectionClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<SelectionBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: 'Backend is not ready.' };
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
      return { ok: true, data: (await res.json()) as T };
    } catch (err) {
      return {
        ok: false,
        error: err instanceof Error ? err.message : 'Model selection request failed.',
      };
    }
  }

  create(planStepId: string, body: CreateSelectionRequestInput) {
    return this.requestJson<{ selection_request: ModelSelectionRequestRecord }>(
      `/api/v1/plan-steps/${encodeURIComponent(planStepId)}/selection`,
      { method: 'POST', body: JSON.stringify(body) }
    );
  }

  getRequest(selectionRequestId: string) {
    return this.requestJson<{ selection_request: ModelSelectionRequestRecord }>(
      `/api/v1/selection-requests/${encodeURIComponent(selectionRequestId)}`
    );
  }

  evaluate(selectionRequestId: string) {
    return this.requestJson<{ selection_decision: ModelSelectionDecisionRecord }>(
      `/api/v1/selection-requests/${encodeURIComponent(selectionRequestId)}/evaluate`,
      { method: 'POST' }
    );
  }

  getDecision(selectionDecisionId: string) {
    return this.requestJson<{ selection_decision: ModelSelectionDecisionRecord }>(
      `/api/v1/selection-decisions/${encodeURIComponent(selectionDecisionId)}`
    );
  }

  listCandidates(selectionDecisionId: string) {
    return this.requestJson<{ items: SelectionCandidateRecord[] }>(
      `/api/v1/selection-decisions/${encodeURIComponent(selectionDecisionId)}/candidates`
    );
  }

  getFallbackRoute(selectionDecisionId: string) {
    return this.requestJson<{ fallback_route: FallbackRouteRecord | null }>(
      `/api/v1/selection-decisions/${encodeURIComponent(selectionDecisionId)}/fallback-route`
    );
  }

  refresh(selectionDecisionId: string) {
    return this.requestJson<{ selection_decision: ModelSelectionDecisionRecord }>(
      `/api/v1/selection-decisions/${encodeURIComponent(selectionDecisionId)}/refresh`,
      { method: 'POST' }
    );
  }

  acceptForGating(selectionDecisionId: string, expectedRevision: number) {
    return this.requestJson<{ selection_decision: ModelSelectionDecisionRecord }>(
      `/api/v1/selection-decisions/${encodeURIComponent(selectionDecisionId)}/accept-for-gating`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  reject(selectionDecisionId: string, expectedRevision: number) {
    return this.requestJson<{ selection_decision: ModelSelectionDecisionRecord }>(
      `/api/v1/selection-decisions/${encodeURIComponent(selectionDecisionId)}/reject`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }
}
