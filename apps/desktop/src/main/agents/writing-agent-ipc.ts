import type { IpcMain } from "electron";

import { WRITING_AGENT_IPC_CHANNELS } from "../../shared/writing-agent-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendWritingAgentClient } from "./backend-writing-agent-client.js";
import { validateWritingId, validateWritingObject } from "./writing-agent-validation.js";

export function registerWritingAgentIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendWritingAgentClient(getConfig);

  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_SETTINGS, () => client.getSettings());
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, (_e, req: unknown) =>
    client.updateSettings(validateWritingObject(req, "writing settings"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_STATUS, () => client.getStatus());
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.ENABLE, () => client.enable());
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.DISABLE, () => client.disable());

  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.LIST_PROJECTS, (_e, query?: unknown) => {
    const pid =
      query && typeof query === "object" && "project_id" in query
        ? validateWritingId((query as { project_id: unknown }).project_id, "project_id")
        : undefined;
    return client.listProjects(pid);
  });
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.CREATE_PROJECT, (_e, req: unknown) =>
    client.createProject(validateWritingObject(req, "create writing project"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_PROJECT, (_e, pid: unknown) =>
    client.getProject(validateWritingId(pid, "project_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.UPDATE_PROJECT, (_e, pid: unknown, req: unknown) =>
    client.updateProject(
      validateWritingId(pid, "project_id"),
      validateWritingObject(req, "update writing project")
    )
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_OUTLINE, (_e, pid: unknown) =>
    client.getOutline(validateWritingId(pid, "project_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.CREATE_OUTLINE, (_e, pid: unknown, req: unknown) =>
    client.createOutline(
      validateWritingId(pid, "project_id"),
      validateWritingObject(req, "create outline")
    )
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.UPDATE_OUTLINE, (_e, pid: unknown, req: unknown) =>
    client.updateOutline(
      validateWritingId(pid, "project_id"),
      validateWritingObject(req, "update outline")
    )
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.APPROVE_OUTLINE, (_e, pid: unknown) =>
    client.approveOutline(validateWritingId(pid, "project_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.LIST_DRAFTS, (_e, pid: unknown) =>
    client.listDrafts(validateWritingId(pid, "project_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.CREATE_DRAFT, (_e, pid: unknown, req: unknown) =>
    client.createDraft(
      validateWritingId(pid, "project_id"),
      validateWritingObject(req, "create draft")
    )
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_DRAFT, (_e, did: unknown) =>
    client.getDraft(validateWritingId(did, "draft_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.REVISE_DRAFT, (_e, did: unknown, req: unknown) =>
    client.reviseDraft(
      validateWritingId(did, "draft_id"),
      validateWritingObject(req, "revise draft")
    )
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.REVIEW_DRAFT, (_e, did: unknown) =>
    client.reviewDraft(validateWritingId(did, "draft_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_CLAIMS, (_e, did: unknown) =>
    client.getClaims(validateWritingId(did, "draft_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_CITATIONS, (_e, did: unknown) =>
    client.getCitations(validateWritingId(did, "draft_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.GET_EDITORIAL_REVIEW, (_e, did: unknown) =>
    client.getEditorialReview(validateWritingId(did, "draft_id"))
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.EXPORT_DRAFT, (_e, did: unknown, req: unknown) =>
    client.exportDraft(
      validateWritingId(did, "draft_id"),
      validateWritingObject(req, "export draft")
    )
  );
  ipcMain.handle(WRITING_AGENT_IPC_CHANNELS.CANCEL_TASK, (_e, tid: unknown) =>
    client.cancelTask(validateWritingId(tid, "task_id"))
  );
}
