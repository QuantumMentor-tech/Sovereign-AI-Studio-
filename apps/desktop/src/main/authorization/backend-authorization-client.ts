/**
 * Electron-main HTTP client for Phase 8 Step 48 Authorization & Approval APIs.
 */
import type { ApprovalRequestRecord, ApproveApprovalInput } from '../../shared/approval-contracts.js';
import type {
  AuthorizationDecisionRecord,
  AuthorizationGrantRecord,
} from '../../shared/authorization-contracts.js';
import type { AuthorizationPolicyVersions } from '../../shared/permission-contracts.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';

export interface AuthorizationBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendAuthorizationClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<AuthorizationBridgeResult<T>> {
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
        error: err instanceof Error ? err.message : 'Authorization request failed.',
      };
    }
  }

  create(planStepId: string, selectionDecisionId: string) {
    return this.requestJson<{ authorization: AuthorizationDecisionRecord }>(
      `/api/v1/plan-steps/${encodeURIComponent(planStepId)}/authorization`,
      {
        method: 'POST',
        body: JSON.stringify({ selection_decision_id: selectionDecisionId }),
      }
    );
  }

  listApprovals(query?: {
    status?: string;
    gate_kind?: string;
    plan_id?: string;
    agent_id?: string;
    limit?: number;
  }) {
    const params = new URLSearchParams();
    if (query?.status) params.set('status', query.status);
    if (query?.gate_kind) params.set('gate_kind', query.gate_kind);
    if (query?.plan_id) params.set('plan_id', query.plan_id);
    if (query?.agent_id) params.set('agent_id', query.agent_id);
    if (typeof query?.limit === 'number') params.set('limit', String(query.limit));
    const qs = params.toString() ? `?${params.toString()}` : '';
    return this.requestJson<{ items: ApprovalRequestRecord[] }>(`/api/v1/approval-requests${qs}`);
  }

  getApproval(approvalRequestId: string) {
    return this.requestJson<{ approval_request: ApprovalRequestRecord }>(
      `/api/v1/approval-requests/${encodeURIComponent(approvalRequestId)}`
    );
  }

  approve(approvalRequestId: string, body: ApproveApprovalInput) {
    return this.requestJson<{ approval_request: ApprovalRequestRecord }>(
      `/api/v1/approval-requests/${encodeURIComponent(approvalRequestId)}/approve`,
      { method: 'POST', body: JSON.stringify(body) }
    );
  }

  deny(approvalRequestId: string, expectedRevision: number) {
    return this.requestJson<{ approval_request: ApprovalRequestRecord }>(
      `/api/v1/approval-requests/${encodeURIComponent(approvalRequestId)}/deny`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  revokeApproval(approvalRequestId: string, expectedRevision: number) {
    return this.requestJson<{ approval_request: ApprovalRequestRecord }>(
      `/api/v1/approval-requests/${encodeURIComponent(approvalRequestId)}/revoke`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  getGrant(authorizationGrantId: string) {
    return this.requestJson<{ grant: AuthorizationGrantRecord }>(
      `/api/v1/authorization-grants/${encodeURIComponent(authorizationGrantId)}`
    );
  }

  revokeGrant(authorizationGrantId: string, expectedRevision: number) {
    return this.requestJson<{ grant: AuthorizationGrantRecord }>(
      `/api/v1/authorization-grants/${encodeURIComponent(authorizationGrantId)}/revoke`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  refreshGrant(authorizationGrantId: string) {
    return this.requestJson<{ authorization: AuthorizationDecisionRecord }>(
      `/api/v1/authorization-grants/${encodeURIComponent(authorizationGrantId)}/refresh`,
      { method: 'POST' }
    );
  }

  getPolicies() {
    return this.requestJson<{ policies: AuthorizationPolicyVersions }>('/api/v1/authorization/policies');
  }
}
