import type { IpcMain } from "electron";

import type { CreateEmailDraftRequest, UpdateEmailDraftRequest } from "../../shared/email-draft-contracts.js";
import type { InspectProductivityRequest } from "../../shared/productivity-tool-contracts.js";
import { PRODUCTIVITY_TOOL_IPC_CHANNELS } from "../../shared/productivity-tool-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendProductivityClient } from "./backend-productivity-client.js";
import {
  validateProductivityId,
  validateProductivityRevision,
  validateRelativePathInput,
} from "./productivity-validation.js";

export function registerProductivityIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendProductivityClient(getConfig);

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_FORMATS, () => client.listFormats());

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_FORMAT, async (_evt, formatId: unknown) => {
    try {
      return await client.getFormat(validateProductivityId(formatId, "formatId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid formatId." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.INSPECT, async (_evt, req: unknown) => {
    if (!req || typeof req !== "object") {
      return { ok: false, error: "Invalid inspect request." };
    }
    const r = req as InspectProductivityRequest;
    try {
      return await client.inspect({
        workspace_root_id: validateProductivityId(r.workspace_root_id, "workspace_root_id"),
        relative_path: validateRelativePathInput(r.relative_path),
      });
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid inspect request." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_DOCUMENTS, async (_evt, query?: unknown) => {
    const wsId =
      query && typeof query === "object" && typeof (query as { workspace_root_id?: unknown }).workspace_root_id === "string"
        ? (query as { workspace_root_id: string }).workspace_root_id
        : undefined;
    return client.listDocuments(wsId);
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_DOCUMENT, async (_evt, id: unknown) => {
    try {
      return await client.getDocument(validateProductivityId(id, "documentId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid documentId." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_SPREADSHEETS, async (_evt, query?: unknown) => {
    const wsId =
      query && typeof query === "object" && typeof (query as { workspace_root_id?: unknown }).workspace_root_id === "string"
        ? (query as { workspace_root_id: string }).workspace_root_id
        : undefined;
    return client.listSpreadsheets(wsId);
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_SPREADSHEET, async (_evt, id: unknown) => {
    try {
      return await client.getSpreadsheet(validateProductivityId(id, "workbookId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid workbookId." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_EMAIL_MESSAGES, () => client.listEmailMessages());

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_EMAIL_MESSAGE, async (_evt, id: unknown) => {
    try {
      return await client.getEmailMessage(validateProductivityId(id, "messageId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid messageId." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_EMAIL_DRAFTS, () => client.listEmailDrafts());

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_EMAIL_DRAFT, async (_evt, id: unknown) => {
    try {
      return await client.getEmailDraft(validateProductivityId(id, "draftId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid draftId." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.CREATE_EMAIL_DRAFT, async (_evt, req: unknown) => {
    if (!req || typeof req !== "object") {
      return { ok: false, error: "Invalid createEmailDraft request." };
    }
    return client.createEmailDraft(req as CreateEmailDraftRequest);
  });

  ipcMain.handle(
    PRODUCTIVITY_TOOL_IPC_CHANNELS.UPDATE_EMAIL_DRAFT,
    async (_evt, draftId: unknown, req: unknown) => {
      try {
        const validId = validateProductivityId(draftId, "draftId");
        return await client.updateEmailDraft(validId, req as UpdateEmailDraftRequest);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid updateEmailDraft request." };
      }
    }
  );

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_DATA_PROFILES, () => client.listDataProfiles());

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_DATA_PROFILE, async (_evt, id: unknown) => {
    try {
      return await client.getDataProfile(validateProductivityId(id, "profileId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid profileId." };
    }
  });

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.LIST_TRANSFORMATIONS, () => client.listTransformations());

  ipcMain.handle(PRODUCTIVITY_TOOL_IPC_CHANNELS.GET_TRANSFORMATION, async (_evt, id: unknown) => {
    try {
      return await client.getTransformation(validateProductivityId(id, "transformationId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid transformationId." };
    }
  });

  ipcMain.handle(
    PRODUCTIVITY_TOOL_IPC_CHANNELS.APPROVE_TRANSFORMATION,
    async (_evt, id: unknown, req: unknown) => {
      try {
        const rev =
          req && typeof req === "object"
            ? validateProductivityRevision((req as { expected_revision?: unknown }).expected_revision)
            : validateProductivityRevision(req);
        return await client.approveTransformation(
          validateProductivityId(id, "transformationId"),
          rev
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid approveTransformation." };
      }
    }
  );

  ipcMain.handle(
    PRODUCTIVITY_TOOL_IPC_CHANNELS.REJECT_TRANSFORMATION,
    async (_evt, id: unknown, rev: unknown) => {
      try {
        return await client.rejectTransformation(
          validateProductivityId(id, "transformationId"),
          validateProductivityRevision(rev)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid rejectTransformation." };
      }
    }
  );
}
