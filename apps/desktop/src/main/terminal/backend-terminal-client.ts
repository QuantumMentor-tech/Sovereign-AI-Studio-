import type { CommandProfileRecord } from "../../shared/command-profile-contracts.js";
import type { SandboxBackendRecord } from "../../shared/sandbox-contracts.js";
import type {
  CommandProposalRecord,
  CreateCommandProposalRequest,
  SandboxDetectedChange,
  TerminalExecutionRecord,
} from "../../shared/terminal-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface TerminalBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendTerminalClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<TerminalBridgeResult<T>> {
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
        `Terminal request failed with status ${resp.status}`;
      return { ok: false, error: msg };
    }
    return { ok: true, data: body as T };
  }

  async listSandboxBackends(): Promise<TerminalBridgeResult<{ backends: SandboxBackendRecord[] }>> {
    return this.requestJson("/api/v1/terminal/sandbox-backends");
  }

  async probeSandboxBackends(): Promise<TerminalBridgeResult<{ backends: SandboxBackendRecord[] }>> {
    return this.requestJson("/api/v1/terminal/sandbox-backends/probe", { method: "POST" });
  }

  async listCommandProfiles(): Promise<TerminalBridgeResult<{ profiles: CommandProfileRecord[] }>> {
    return this.requestJson("/api/v1/terminal/command-profiles");
  }

  async getCommandProfile(
    profileId: string
  ): Promise<TerminalBridgeResult<{ profile: CommandProfileRecord }>> {
    return this.requestJson(`/api/v1/terminal/command-profiles/${encodeURIComponent(profileId)}`);
  }

  async createProposal(
    req: CreateCommandProposalRequest
  ): Promise<TerminalBridgeResult<{ proposal: CommandProposalRecord }>> {
    return this.requestJson("/api/v1/terminal/command-proposals", {
      method: "POST",
      body: JSON.stringify(req),
    });
  }

  async listProposals(
    workspaceRootId?: string
  ): Promise<TerminalBridgeResult<{ proposals: CommandProposalRecord[] }>> {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson(`/api/v1/terminal/command-proposals${qs}`);
  }

  async getProposal(
    proposalId: string
  ): Promise<TerminalBridgeResult<{ proposal: CommandProposalRecord }>> {
    return this.requestJson(`/api/v1/terminal/command-proposals/${encodeURIComponent(proposalId)}`);
  }

  async approveProposal(
    proposalId: string,
    expectedRevision: number
  ): Promise<TerminalBridgeResult<{ proposal: CommandProposalRecord }>> {
    return this.requestJson(
      `/api/v1/terminal/command-proposals/${encodeURIComponent(proposalId)}/approve`,
      {
        method: "POST",
        body: JSON.stringify({ expected_revision: expectedRevision }),
      }
    );
  }

  async rejectProposal(
    proposalId: string,
    expectedRevision: number
  ): Promise<TerminalBridgeResult<{ proposal: CommandProposalRecord }>> {
    return this.requestJson(
      `/api/v1/terminal/command-proposals/${encodeURIComponent(proposalId)}/reject`,
      {
        method: "POST",
        body: JSON.stringify({ expected_revision: expectedRevision }),
      }
    );
  }

  async listExecutions(
    workspaceRootId?: string
  ): Promise<TerminalBridgeResult<{ executions: TerminalExecutionRecord[] }>> {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson(`/api/v1/terminal/executions${qs}`);
  }

  async getExecution(
    executionId: string
  ): Promise<TerminalBridgeResult<{ execution: TerminalExecutionRecord }>> {
    return this.requestJson(`/api/v1/terminal/executions/${encodeURIComponent(executionId)}`);
  }

  async cancelExecution(
    executionId: string
  ): Promise<TerminalBridgeResult<{ execution: TerminalExecutionRecord }>> {
    return this.requestJson(`/api/v1/terminal/executions/${encodeURIComponent(executionId)}/cancel`, {
      method: "POST",
    });
  }

  async getChanges(
    executionId: string
  ): Promise<TerminalBridgeResult<{ changes: SandboxDetectedChange[]; imported_proposal_id: string | null }>> {
    return this.requestJson(`/api/v1/terminal/executions/${encodeURIComponent(executionId)}/changes`);
  }

  async proposeImport(
    executionId: string
  ): Promise<TerminalBridgeResult<{ imported_proposals: unknown[] }>> {
    return this.requestJson(
      `/api/v1/terminal/executions/${encodeURIComponent(executionId)}/propose-import`,
      { method: "POST" }
    );
  }
}
