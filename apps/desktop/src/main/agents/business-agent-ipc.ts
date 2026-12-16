import type { IpcMain } from "electron";

import { BUSINESS_AGENT_IPC_CHANNELS } from "../../shared/business-agent-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendBusinessAgentClient } from "./backend-business-agent-client.js";
import { validateBusinessId, validateBusinessObject } from "./business-agent-validation.js";

export function registerBusinessAgentIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendBusinessAgentClient(getConfig);

  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.GET_SETTINGS, () => client.getSettings());
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, (_e, req: unknown) =>
    client.updateSettings(validateBusinessObject(req, "business settings"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.GET_STATUS, () => client.getStatus());
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.ENABLE, () => client.enable());
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.DISABLE, () => client.disable());

  const pidFromQuery = (q: unknown): string | undefined =>
    q && typeof q === "object" && "project_id" in q
      ? validateBusinessId((q as { project_id: unknown }).project_id, "project_id")
      : undefined;

  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.LIST_EMAIL_DRAFTS, (_e, q?: unknown) =>
    client.listEmailDrafts(pidFromQuery(q))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.CREATE_EMAIL_DRAFT, (_e, req: unknown) =>
    client.createEmailDraft(validateBusinessObject(req, "create email draft"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.GET_EMAIL_DRAFT, (_e, did: unknown) =>
    client.getEmailDraft(validateBusinessId(did, "draft_id"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.UPDATE_EMAIL_DRAFT, (_e, did: unknown, req: unknown) =>
    client.updateEmailDraft(
      validateBusinessId(did, "draft_id"),
      validateBusinessObject(req, "update email draft")
    )
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.REVIEW_EMAIL_DRAFT, (_e, did: unknown) =>
    client.reviewEmailDraft(validateBusinessId(did, "draft_id"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.EXPORT_EMAIL_DRAFT, (_e, did: unknown, req: unknown) =>
    client.exportEmailDraft(
      validateBusinessId(did, "draft_id"),
      validateBusinessObject(req, "export email draft")
    )
  );

  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.LIST_AGENDAS, (_e, q?: unknown) =>
    client.listAgendas(pidFromQuery(q))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.CREATE_AGENDA, (_e, req: unknown) =>
    client.createAgenda(validateBusinessObject(req, "create agenda"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.LIST_MEETING_NOTES, (_e, q?: unknown) =>
    client.listMeetingNotes(pidFromQuery(q))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.CREATE_MEETING_NOTES, (_e, req: unknown) =>
    client.createMeetingNotes(validateBusinessObject(req, "create meeting notes"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.LIST_ACTION_ITEMS, (_e, q?: unknown) =>
    client.listActionItems(pidFromQuery(q))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.CREATE_ACTION_ITEM, (_e, req: unknown) =>
    client.createActionItem(validateBusinessObject(req, "create action item"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.UPDATE_ACTION_ITEM, (_e, aid: unknown, req: unknown) =>
    client.updateActionItem(
      validateBusinessId(aid, "action_item_id"),
      validateBusinessObject(req, "update action item")
    )
  );

  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.LIST_DOCUMENTS, (_e, q?: unknown) =>
    client.listDocuments(pidFromQuery(q))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.CREATE_DOCUMENT, (_e, req: unknown) =>
    client.createDocument(validateBusinessObject(req, "create business document"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.GET_DOCUMENT, (_e, docId: unknown) =>
    client.getDocument(validateBusinessId(docId, "document_id"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.REVIEW_DOCUMENT, (_e, docId: unknown) =>
    client.reviewDocument(validateBusinessId(docId, "document_id"))
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.EXPORT_DOCUMENT, (_e, docId: unknown, req: unknown) =>
    client.exportDocument(
      validateBusinessId(docId, "document_id"),
      validateBusinessObject(req, "export business document")
    )
  );
  ipcMain.handle(BUSINESS_AGENT_IPC_CHANNELS.CANCEL_TASK, (_e, tid: unknown) =>
    client.cancelTask(validateBusinessId(tid, "task_id"))
  );
}
