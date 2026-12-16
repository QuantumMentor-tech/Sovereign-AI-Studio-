import type {
  GeneralAssistantSessionState,
  GeneralAssistantSettings,
  GeneralAssistantStatus,
} from "../../shared/general-assistant-contracts.js";
import type { GeneralAssistantToolProposal } from "../../shared/general-assistant-action-contracts.js";
import type { GeneralAssistantEvaluationRunResult } from "../../shared/general-assistant-evaluation-contracts.js";
import type { GeneralAssistantResponse } from "../../shared/general-assistant-response-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface GeneralAssistantBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendGeneralAssistantClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<GeneralAssistantBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: "Backend is not ready." };
    const headers: Record<string, string> = {
      Authorization: `Bearer ${cfg.token}`,
      "Content-Type": "application/json",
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
        parsed && typeof parsed === "object" && "detail" in parsed
          ? String((parsed as { detail: unknown }).detail)
          : `HTTP ${resp.status}`;
      return { ok: false, error: detail };
    }
    return { ok: true, data: parsed as T };
  }

  getStatus(): Promise<GeneralAssistantBridgeResult<GeneralAssistantStatus>> {
    return this.requestJson("/api/v1/agents/general-assistant/status");
  }

  getSettings(): Promise<GeneralAssistantBridgeResult<GeneralAssistantSettings>> {
    return this.requestJson("/api/v1/agents/general-assistant/settings");
  }

  updateSettings(
    payload: Record<string, unknown>
  ): Promise<GeneralAssistantBridgeResult<GeneralAssistantSettings>> {
    return this.requestJson("/api/v1/agents/general-assistant/settings", {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  }

  respond(
    payload: Record<string, unknown>
  ): Promise<GeneralAssistantBridgeResult<GeneralAssistantResponse>> {
    return this.requestJson("/api/v1/agents/general-assistant/respond", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listSessions(): Promise<
    GeneralAssistantBridgeResult<{ sessions: GeneralAssistantSessionState[] }>
  > {
    return this.requestJson("/api/v1/agents/general-assistant/sessions");
  }

  listResponses(
    sessionId?: string
  ): Promise<GeneralAssistantBridgeResult<{ responses: Record<string, unknown>[] }>> {
    const qs = sessionId ? `?session_id=${encodeURIComponent(sessionId)}` : "";
    return this.requestJson(`/api/v1/agents/general-assistant/responses${qs}`);
  }

  listToolProposals(
    sessionId?: string
  ): Promise<GeneralAssistantBridgeResult<{ proposals: GeneralAssistantToolProposal[] }>> {
    const qs = sessionId ? `?session_id=${encodeURIComponent(sessionId)}` : "";
    return this.requestJson(`/api/v1/agents/general-assistant/tool-proposals${qs}`);
  }

  approveToolProposal(
    proposalId: string,
    reason?: string
  ): Promise<GeneralAssistantBridgeResult<GeneralAssistantToolProposal>> {
    return this.requestJson(
      `/api/v1/agents/general-assistant/tool-proposals/${encodeURIComponent(proposalId)}/approve`,
      {
        method: "POST",
        body: JSON.stringify({ reason }),
      }
    );
  }

  rejectToolProposal(
    proposalId: string,
    reason?: string
  ): Promise<GeneralAssistantBridgeResult<GeneralAssistantToolProposal>> {
    return this.requestJson(
      `/api/v1/agents/general-assistant/tool-proposals/${encodeURIComponent(proposalId)}/reject`,
      {
        method: "POST",
        body: JSON.stringify({ reason }),
      }
    );
  }

  executeToolProposal(
    proposalId: string
  ): Promise<GeneralAssistantBridgeResult<GeneralAssistantToolProposal>> {
    return this.requestJson(
      `/api/v1/agents/general-assistant/tool-proposals/${encodeURIComponent(proposalId)}/execute`,
      { method: "POST" }
    );
  }

  runEvaluation(): Promise<
    GeneralAssistantBridgeResult<GeneralAssistantEvaluationRunResult>
  > {
    return this.requestJson("/api/v1/agents/general-assistant/evaluations/run", {
      method: "POST",
    });
  }
}
