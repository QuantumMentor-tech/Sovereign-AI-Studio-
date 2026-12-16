import type { IpcMain } from "electron";

import { GENERAL_ASSISTANT_IPC_CHANNELS } from "../../shared/general-assistant-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendGeneralAssistantClient } from "./backend-general-assistant-client.js";
import { GeneralAssistantEventStore } from "./general-assistant-event-store.js";
import {
  validateAssistantId,
  validateAssistantObject,
} from "./general-assistant-validation.js";

export function registerGeneralAssistantIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendGeneralAssistantClient(getConfig);
  const events = new GeneralAssistantEventStore();

  ipcMain.handle(GENERAL_ASSISTANT_IPC_CHANNELS.GET_STATUS, () =>
    client.getStatus()
  );

  ipcMain.handle(GENERAL_ASSISTANT_IPC_CHANNELS.GET_SETTINGS, () =>
    client.getSettings()
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.UPDATE_SETTINGS,
    async (_evt, req: unknown) => {
      try {
        const obj = validateAssistantObject(req, "general assistant settings");
        const res = await client.updateSettings(obj);
        if (res.ok) events.record("settings_updated");
        return res;
      } catch (err) {
        return {
          ok: false,
          error: err instanceof Error ? err.message : "Invalid settings payload.",
        };
      }
    }
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.RESPOND,
    async (_evt, req: unknown) => {
      try {
        const obj = validateAssistantObject(req, "general assistant respond");
        const res = await client.respond(obj);
        if (res.ok && res.data) {
          events.record("response_completed", res.data.session_id);
        }
        return res;
      } catch (err) {
        return {
          ok: false,
          error: err instanceof Error ? err.message : "Invalid respond payload.",
        };
      }
    }
  );

  ipcMain.handle(GENERAL_ASSISTANT_IPC_CHANNELS.LIST_SESSIONS, () =>
    client.listSessions()
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.LIST_RESPONSES,
    async (_evt, sessionId?: unknown) => {
      const sid =
        typeof sessionId === "string" && sessionId.length > 0
          ? validateAssistantId(sessionId, "session_id")
          : undefined;
      return client.listResponses(sid);
    }
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.LIST_TOOL_PROPOSALS,
    async (_evt, sessionId?: unknown) => {
      const sid =
        typeof sessionId === "string" && sessionId.length > 0
          ? validateAssistantId(sessionId, "session_id")
          : undefined;
      return client.listToolProposals(sid);
    }
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.APPROVE_TOOL_PROPOSAL,
    async (_evt, proposalId: unknown, reason?: unknown) => {
      try {
        const pid = validateAssistantId(proposalId, "proposal_id");
        const r = typeof reason === "string" ? reason : undefined;
        const res = await client.approveToolProposal(pid, r);
        if (res.ok) events.record("tool_proposal_approved");
        return res;
      } catch (err) {
        return {
          ok: false,
          error: err instanceof Error ? err.message : "Invalid proposal approval.",
        };
      }
    }
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.REJECT_TOOL_PROPOSAL,
    async (_evt, proposalId: unknown, reason?: unknown) => {
      try {
        const pid = validateAssistantId(proposalId, "proposal_id");
        const r = typeof reason === "string" ? reason : undefined;
        const res = await client.rejectToolProposal(pid, r);
        if (res.ok) events.record("tool_proposal_rejected");
        return res;
      } catch (err) {
        return {
          ok: false,
          error: err instanceof Error ? err.message : "Invalid proposal rejection.",
        };
      }
    }
  );

  ipcMain.handle(
    GENERAL_ASSISTANT_IPC_CHANNELS.EXECUTE_TOOL_PROPOSAL,
    async (_evt, proposalId: unknown) => {
      try {
        const pid = validateAssistantId(proposalId, "proposal_id");
        const res = await client.executeToolProposal(pid);
        if (res.ok) events.record("tool_proposal_executed");
        return res;
      } catch (err) {
        return {
          ok: false,
          error: err instanceof Error ? err.message : "Invalid proposal execution.",
        };
      }
    }
  );

  ipcMain.handle(GENERAL_ASSISTANT_IPC_CHANNELS.RUN_EVALUATION, () =>
    client.runEvaluation()
  );
}
