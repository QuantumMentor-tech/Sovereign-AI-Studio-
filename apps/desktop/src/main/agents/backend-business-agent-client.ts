import type {
  BusinessAgentSettings,
  BusinessAgentStatus,
} from "../../shared/business-agent-contracts.js";
import type { BusinessDocumentRecord } from "../../shared/business-document-contracts.js";
import type { BusinessEmailDraftRecord } from "../../shared/business-email-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface BusinessAgentBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendBusinessAgentClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<BusinessAgentBridgeResult<T>> {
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

  getSettings(): Promise<BusinessAgentBridgeResult<BusinessAgentSettings>> {
    return this.requestJson("/api/v1/agents/business/settings");
  }

  updateSettings(
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<BusinessAgentSettings>> {
    return this.requestJson("/api/v1/agents/business/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  getStatus(): Promise<BusinessAgentBridgeResult<BusinessAgentStatus>> {
    return this.requestJson("/api/v1/agents/business/status");
  }

  enable(): Promise<BusinessAgentBridgeResult<BusinessAgentSettings>> {
    return this.requestJson("/api/v1/agents/business/enable", { method: "POST" });
  }

  disable(): Promise<BusinessAgentBridgeResult<BusinessAgentSettings>> {
    return this.requestJson("/api/v1/agents/business/disable", { method: "POST" });
  }

  listEmailDrafts(
    projectId?: string
  ): Promise<BusinessAgentBridgeResult<{ email_drafts: BusinessEmailDraftRecord[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/business/email-drafts${qs}`);
  }

  createEmailDraft(
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<BusinessEmailDraftRecord>> {
    return this.requestJson("/api/v1/agents/business/email-drafts", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getEmailDraft(
    draftId: string
  ): Promise<BusinessAgentBridgeResult<BusinessEmailDraftRecord>> {
    return this.requestJson(
      `/api/v1/agents/business/email-drafts/${encodeURIComponent(draftId)}`
    );
  }

  updateEmailDraft(
    draftId: string,
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<BusinessEmailDraftRecord>> {
    return this.requestJson(
      `/api/v1/agents/business/email-drafts/${encodeURIComponent(draftId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  reviewEmailDraft(
    draftId: string
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/business/email-drafts/${encodeURIComponent(draftId)}/review`,
      { method: "POST" }
    );
  }

  exportEmailDraft(
    draftId: string,
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/business/email-drafts/${encodeURIComponent(draftId)}/export`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listAgendas(
    projectId?: string
  ): Promise<BusinessAgentBridgeResult<{ agendas: Record<string, unknown>[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/business/meetings/agendas${qs}`);
  }

  createAgenda(
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/business/meetings/agendas", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listMeetingNotes(
    projectId?: string
  ): Promise<BusinessAgentBridgeResult<{ meeting_notes: Record<string, unknown>[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/business/meetings/notes${qs}`);
  }

  createMeetingNotes(
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/business/meetings/notes", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listActionItems(
    projectId?: string
  ): Promise<BusinessAgentBridgeResult<{ action_items: Record<string, unknown>[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/business/action-items${qs}`);
  }

  createActionItem(
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/business/action-items", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  updateActionItem(
    actionItemId: string,
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/business/action-items/${encodeURIComponent(actionItemId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  listDocuments(
    projectId?: string
  ): Promise<BusinessAgentBridgeResult<{ documents: BusinessDocumentRecord[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/business/documents${qs}`);
  }

  createDocument(
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<BusinessDocumentRecord>> {
    return this.requestJson("/api/v1/agents/business/documents", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getDocument(
    documentId: string
  ): Promise<BusinessAgentBridgeResult<BusinessDocumentRecord>> {
    return this.requestJson(
      `/api/v1/agents/business/documents/${encodeURIComponent(documentId)}`
    );
  }

  reviewDocument(
    documentId: string
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/business/documents/${encodeURIComponent(documentId)}/review`,
      { method: "POST" }
    );
  }

  exportDocument(
    documentId: string,
    payload: Record<string, unknown>
  ): Promise<BusinessAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/business/documents/${encodeURIComponent(documentId)}/export`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  cancelTask(taskId: string): Promise<BusinessAgentBridgeResult<Record<string, string>>> {
    return this.requestJson(
      `/api/v1/agents/business/tasks/${encodeURIComponent(taskId)}/cancel`,
      { method: "POST" }
    );
  }
}
