import type { IpcMain } from "electron";

import { TERMINAL_IPC_CHANNELS } from "../../shared/terminal-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendTerminalClient } from "./backend-terminal-client.js";
import {
  validateCreateCommandProposal,
  validateTermId,
  validateTermRevision,
} from "./terminal-validation.js";

export function registerTerminalIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendTerminalClient(getConfig);

  ipcMain.handle(TERMINAL_IPC_CHANNELS.LIST_SANDBOX_BACKENDS, async () =>
    client.listSandboxBackends()
  );
  ipcMain.handle(TERMINAL_IPC_CHANNELS.PROBE_SANDBOX_BACKENDS, async () =>
    client.probeSandboxBackends()
  );
  ipcMain.handle(TERMINAL_IPC_CHANNELS.LIST_COMMAND_PROFILES, async () =>
    client.listCommandProfiles()
  );
  ipcMain.handle(TERMINAL_IPC_CHANNELS.GET_COMMAND_PROFILE, async (_evt, id: unknown) => {
    try {
      return await client.getCommandProfile(validateTermId(id, "profileId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid profileId." };
    }
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.CREATE_PROPOSAL, async (_evt, raw: unknown) => {
    try {
      return await client.createProposal(validateCreateCommandProposal(raw));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid proposal." };
    }
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.LIST_PROPOSALS, async (_evt, rootId?: unknown) => {
    const valid = typeof rootId === "string" && rootId.trim() ? rootId.trim() : undefined;
    return client.listProposals(valid);
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.GET_PROPOSAL, async (_evt, id: unknown) => {
    try {
      return await client.getProposal(validateTermId(id, "proposalId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid proposalId." };
    }
  });
  ipcMain.handle(
    TERMINAL_IPC_CHANNELS.APPROVE_PROPOSAL,
    async (_evt, id: unknown, rev: unknown) => {
      try {
        return await client.approveProposal(
          validateTermId(id, "proposalId"),
          validateTermRevision(rev)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid approve." };
      }
    }
  );
  ipcMain.handle(
    TERMINAL_IPC_CHANNELS.REJECT_PROPOSAL,
    async (_evt, id: unknown, rev: unknown) => {
      try {
        return await client.rejectProposal(
          validateTermId(id, "proposalId"),
          validateTermRevision(rev)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid reject." };
      }
    }
  );
  ipcMain.handle(TERMINAL_IPC_CHANNELS.LIST_EXECUTIONS, async (_evt, rootId?: unknown) => {
    const valid = typeof rootId === "string" && rootId.trim() ? rootId.trim() : undefined;
    return client.listExecutions(valid);
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.GET_EXECUTION, async (_evt, id: unknown) => {
    try {
      return await client.getExecution(validateTermId(id, "executionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionId." };
    }
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.CANCEL_EXECUTION, async (_evt, id: unknown) => {
    try {
      return await client.cancelExecution(validateTermId(id, "executionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionId." };
    }
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.GET_CHANGES, async (_evt, id: unknown) => {
    try {
      return await client.getChanges(validateTermId(id, "executionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionId." };
    }
  });
  ipcMain.handle(TERMINAL_IPC_CHANNELS.PROPOSE_IMPORT, async (_evt, id: unknown) => {
    try {
      return await client.proposeImport(validateTermId(id, "executionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionId." };
    }
  });
}
