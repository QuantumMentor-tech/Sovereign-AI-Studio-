import type { DataProfileRecord } from "../../shared/data-profile-contracts.js";
import type { DocumentRecord } from "../../shared/document-contracts.js";
import type {
  CreateEmailDraftRequest,
  EmailDraftRecord,
  EmailMessageRecord,
  UpdateEmailDraftRequest,
} from "../../shared/email-draft-contracts.js";
import type {
  FormatCapabilityRecord,
  InspectProductivityRequest,
  TransformationProposalRecord,
} from "../../shared/productivity-tool-contracts.js";
import type { SpreadsheetRecord } from "../../shared/spreadsheet-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ProductivityBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendProductivityClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<ProductivityBridgeResult<T>> {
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
      const detail = body.detail as { message?: string } | undefined;
      return {
        ok: false,
        error: detail?.message || (typeof body.error === "string" ? body.error : `HTTP ${resp.status}`),
      };
    }
    return { ok: true, data: body as T };
  }

  listFormats() {
    return this.requestJson<{ formats: FormatCapabilityRecord[] }>("/api/v1/productivity/formats");
  }

  getFormat(formatId: string) {
    return this.requestJson<{ format: FormatCapabilityRecord }>(
      `/api/v1/productivity/formats/${encodeURIComponent(formatId)}`
    );
  }

  inspect(request: InspectProductivityRequest) {
    return this.requestJson<{ detection: unknown; category: string; record: unknown }>(
      "/api/v1/productivity/inspect",
      { method: "POST", body: JSON.stringify(request) }
    );
  }

  listDocuments(workspaceRootId?: string) {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson<{ documents: DocumentRecord[] }>(`/api/v1/productivity/documents${qs}`);
  }

  getDocument(documentId: string) {
    return this.requestJson<{ document: DocumentRecord }>(
      `/api/v1/productivity/documents/${encodeURIComponent(documentId)}`
    );
  }

  listSpreadsheets(workspaceRootId?: string) {
    const qs = workspaceRootId ? `?workspace_root_id=${encodeURIComponent(workspaceRootId)}` : "";
    return this.requestJson<{ spreadsheets: SpreadsheetRecord[] }>(`/api/v1/productivity/spreadsheets${qs}`);
  }

  getSpreadsheet(workbookId: string) {
    return this.requestJson<{ spreadsheet: SpreadsheetRecord }>(
      `/api/v1/productivity/spreadsheets/${encodeURIComponent(workbookId)}`
    );
  }

  listEmailMessages() {
    return this.requestJson<{ messages: EmailMessageRecord[] }>("/api/v1/productivity/email/messages");
  }

  getEmailMessage(messageId: string) {
    return this.requestJson<{ message: EmailMessageRecord }>(
      `/api/v1/productivity/email/messages/${encodeURIComponent(messageId)}`
    );
  }

  listEmailDrafts() {
    return this.requestJson<{ drafts: EmailDraftRecord[] }>("/api/v1/productivity/email/drafts");
  }

  getEmailDraft(draftId: string) {
    return this.requestJson<{ draft: EmailDraftRecord }>(
      `/api/v1/productivity/email/drafts/${encodeURIComponent(draftId)}`
    );
  }

  createEmailDraft(request: CreateEmailDraftRequest) {
    return this.requestJson<{ draft: EmailDraftRecord }>("/api/v1/productivity/email/drafts", {
      method: "POST",
      body: JSON.stringify(request),
    });
  }

  updateEmailDraft(draftId: string, request: UpdateEmailDraftRequest) {
    return this.requestJson<{ draft: EmailDraftRecord }>(
      `/api/v1/productivity/email/drafts/${encodeURIComponent(draftId)}`,
      { method: "PATCH", body: JSON.stringify(request) }
    );
  }

  listDataProfiles() {
    return this.requestJson<{ profiles: DataProfileRecord[] }>("/api/v1/productivity/data/profiles");
  }

  getDataProfile(profileId: string) {
    return this.requestJson<{ profile: DataProfileRecord }>(
      `/api/v1/productivity/data/profiles/${encodeURIComponent(profileId)}`
    );
  }

  listTransformations() {
    return this.requestJson<{ transformations: TransformationProposalRecord[] }>(
      "/api/v1/productivity/transformations"
    );
  }

  getTransformation(transformationId: string) {
    return this.requestJson<{ transformation: TransformationProposalRecord }>(
      `/api/v1/productivity/transformations/${encodeURIComponent(transformationId)}`
    );
  }

  approveTransformation(transformationId: string, expectedRevision: number) {
    return this.requestJson<{ transformation: TransformationProposalRecord }>(
      `/api/v1/productivity/transformations/${encodeURIComponent(transformationId)}/approve`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  rejectTransformation(transformationId: string, expectedRevision: number) {
    return this.requestJson<{ transformation: TransformationProposalRecord }>(
      `/api/v1/productivity/transformations/${encodeURIComponent(transformationId)}/reject`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }
}
