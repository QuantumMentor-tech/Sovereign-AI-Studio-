import type {
  ChangeOperationRecord,
  ChangeProposalRecord,
} from "../../shared/workspace-change-contracts.js";
import type { WorkspaceRootRecord } from "../../shared/workspace-root-contracts.js";
import type { WorkspaceQuarantineItemRecord } from "../../shared/workspace-tool-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface WorkspaceBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendWorkspaceToolClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<WorkspaceBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: "Backend is not ready." };
    const headers: Record<string, string> = {
      Authorization: `Bearer ${cfg.token}`,
      "Content-Type": "application/json",
    };
    const resp = await fetch(`${cfg.baseUrl}${path}`, {
      ...init,
      headers: { ...headers, ...(init?.headers as Record<string, string> | undefined) },
    });
    const body = (await resp.json().catch(() => ({}))) as Record<string, unknown>;
    if (!resp.ok) {
      const detail = body.detail as Record<string, unknown> | undefined;
      const msg =
        (detail && typeof detail.message === "string" ? detail.message : null) ??
        `Workspace request failed with status ${resp.status}`;
      return { ok: false, error: msg };
    }
    return { ok: true, data: body as T };
  }

  async registerRoot(payload: {
    project_id: string;
    workspace_id?: string;
    safe_name: string;
    canonical_path: string;
  }): Promise<WorkspaceBridgeResult<{ workspace_root: WorkspaceRootRecord }>> {
    return this.requestJson("/api/v1/workspace-roots/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  async listRoots(query?: {
    project_id?: string;
    workspace_id?: string;
  }): Promise<WorkspaceBridgeResult<{ workspace_roots: WorkspaceRootRecord[] }>> {
    const params = new URLSearchParams();
    if (query?.project_id) params.set("project_id", query.project_id);
    if (query?.workspace_id) params.set("workspace_id", query.workspace_id);
    const qs = params.toString();
    return this.requestJson(`/api/v1/workspace-roots${qs ? `?${qs}` : ""}`);
  }

  async getRoot(rootId: string): Promise<WorkspaceBridgeResult<{ workspace_root: WorkspaceRootRecord }>> {
    return this.requestJson(`/api/v1/workspace-roots/${encodeURIComponent(rootId)}`);
  }

  async validateRoot(rootId: string): Promise<WorkspaceBridgeResult<{ workspace_root: WorkspaceRootRecord }>> {
    return this.requestJson(`/api/v1/workspace-roots/${encodeURIComponent(rootId)}/validate`, {
      method: "POST",
    });
  }

  async revokeRoot(
    rootId: string,
    expectedRevision: number
  ): Promise<WorkspaceBridgeResult<{ workspace_root: WorkspaceRootRecord }>> {
    return this.requestJson(`/api/v1/workspace-roots/${encodeURIComponent(rootId)}/revoke`, {
      method: "POST",
      body: JSON.stringify({ expected_revision: expectedRevision }),
    });
  }

  async listProposals(query?: {
    workspace_root_id?: string;
    state?: string;
  }): Promise<WorkspaceBridgeResult<{ proposals: ChangeProposalRecord[] }>> {
    const params = new URLSearchParams();
    if (query?.workspace_root_id) params.set("workspace_root_id", query.workspace_root_id);
    if (query?.state) params.set("state", query.state);
    const qs = params.toString();
    return this.requestJson(`/api/v1/workspace-change-proposals${qs ? `?${qs}` : ""}`);
  }

  async getProposal(
    proposalId: string
  ): Promise<WorkspaceBridgeResult<{ proposal: ChangeProposalRecord }>> {
    return this.requestJson(`/api/v1/workspace-change-proposals/${encodeURIComponent(proposalId)}`);
  }

  async approveProposal(
    proposalId: string,
    expectedRevision: number
  ): Promise<WorkspaceBridgeResult<{ proposal: ChangeProposalRecord }>> {
    return this.requestJson(
      `/api/v1/workspace-change-proposals/${encodeURIComponent(proposalId)}/approve`,
      {
        method: "POST",
        body: JSON.stringify({ expected_revision: expectedRevision }),
      }
    );
  }

  async rejectProposal(
    proposalId: string,
    expectedRevision: number
  ): Promise<WorkspaceBridgeResult<{ proposal: ChangeProposalRecord }>> {
    return this.requestJson(
      `/api/v1/workspace-change-proposals/${encodeURIComponent(proposalId)}/reject`,
      {
        method: "POST",
        body: JSON.stringify({ expected_revision: expectedRevision }),
      }
    );
  }

  async listOperations(
    workspaceRootId?: string
  ): Promise<WorkspaceBridgeResult<{ operations: ChangeOperationRecord[] }>> {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson(`/api/v1/workspace-change-operations${qs}`);
  }

  async getOperation(
    operationId: string
  ): Promise<WorkspaceBridgeResult<{ operation: ChangeOperationRecord }>> {
    return this.requestJson(`/api/v1/workspace-change-operations/${encodeURIComponent(operationId)}`);
  }

  async listQuarantine(
    workspaceRootId?: string
  ): Promise<WorkspaceBridgeResult<{ quarantine_items: WorkspaceQuarantineItemRecord[] }>> {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson(`/api/v1/workspace-quarantine${qs}`);
  }
}
