import type {
  GitBranchRecord,
  GitCommitRecord,
  GitStatusEntry,
} from "../../shared/git-contracts.js";
import type {
  GitOperationRecord,
  GitProposalRecord,
} from "../../shared/git-proposal-contracts.js";
import type { GitRepositoryRecord } from "../../shared/git-repository-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface GitBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendGitClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<GitBridgeResult<T>> {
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
        `Git request failed with status ${resp.status}`;
      return { ok: false, error: msg };
    }
    return { ok: true, data: body as T };
  }

  async discoverRepositories(
    workspaceRootId: string
  ): Promise<GitBridgeResult<{ repositories: GitRepositoryRecord[] }>> {
    return this.requestJson("/api/v1/git/repositories/discover", {
      method: "POST",
      body: JSON.stringify({ workspace_root_id: workspaceRootId }),
    });
  }

  async listRepositories(
    workspaceRootId?: string
  ): Promise<GitBridgeResult<{ repositories: GitRepositoryRecord[] }>> {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson(`/api/v1/git/repositories${qs}`);
  }

  async getRepository(
    repositoryId: string
  ): Promise<GitBridgeResult<{ repository: GitRepositoryRecord }>> {
    return this.requestJson(`/api/v1/git/repositories/${encodeURIComponent(repositoryId)}`);
  }

  async validateRepository(
    repositoryId: string
  ): Promise<GitBridgeResult<{ repository: GitRepositoryRecord }>> {
    return this.requestJson(`/api/v1/git/repositories/${encodeURIComponent(repositoryId)}/validate`, {
      method: "POST",
    });
  }

  async revokeRepository(
    repositoryId: string,
    expectedRevision: number
  ): Promise<GitBridgeResult<{ repository: GitRepositoryRecord }>> {
    return this.requestJson(`/api/v1/git/repositories/${encodeURIComponent(repositoryId)}/revoke`, {
      method: "POST",
      body: JSON.stringify({ expected_revision: expectedRevision }),
    });
  }

  async getStatus(
    repositoryId: string
  ): Promise<GitBridgeResult<{ repository: GitRepositoryRecord; entries: GitStatusEntry[] }>> {
    return this.requestJson(`/api/v1/git/repositories/${encodeURIComponent(repositoryId)}/status`);
  }

  async listBranches(
    repositoryId: string
  ): Promise<GitBridgeResult<{ branches: GitBranchRecord[] }>> {
    return this.requestJson(`/api/v1/git/repositories/${encodeURIComponent(repositoryId)}/branches`);
  }

  async listHistory(
    repositoryId: string,
    limit?: number
  ): Promise<GitBridgeResult<{ commits: GitCommitRecord[] }>> {
    const qs = limit !== undefined ? `?limit=${limit}` : "";
    return this.requestJson(`/api/v1/git/repositories/${encodeURIComponent(repositoryId)}/history${qs}`);
  }

  async listProposals(
    repositoryId?: string
  ): Promise<GitBridgeResult<{ proposals: GitProposalRecord[] }>> {
    const qs = repositoryId ? `?repository_id=${encodeURIComponent(repositoryId)}` : "";
    return this.requestJson(`/api/v1/git/proposals${qs}`);
  }

  async getProposal(proposalId: string): Promise<GitBridgeResult<{ proposal: GitProposalRecord }>> {
    return this.requestJson(`/api/v1/git/proposals/${encodeURIComponent(proposalId)}`);
  }

  async approveProposal(
    proposalId: string,
    expectedRevision: number
  ): Promise<GitBridgeResult<{ proposal: GitProposalRecord }>> {
    return this.requestJson(`/api/v1/git/proposals/${encodeURIComponent(proposalId)}/approve`, {
      method: "POST",
      body: JSON.stringify({ expected_revision: expectedRevision }),
    });
  }

  async rejectProposal(
    proposalId: string,
    expectedRevision: number
  ): Promise<GitBridgeResult<{ proposal: GitProposalRecord }>> {
    return this.requestJson(`/api/v1/git/proposals/${encodeURIComponent(proposalId)}/reject`, {
      method: "POST",
      body: JSON.stringify({ expected_revision: expectedRevision }),
    });
  }

  async listOperations(
    repositoryId?: string
  ): Promise<GitBridgeResult<{ operations: GitOperationRecord[] }>> {
    const qs = repositoryId ? `?repository_id=${encodeURIComponent(repositoryId)}` : "";
    return this.requestJson(`/api/v1/git/operations${qs}`);
  }

  async getOperation(
    operationId: string
  ): Promise<GitBridgeResult<{ operation: GitOperationRecord }>> {
    return this.requestJson(`/api/v1/git/operations/${encodeURIComponent(operationId)}`);
  }
}
