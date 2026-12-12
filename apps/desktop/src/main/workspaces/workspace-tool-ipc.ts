import type { IpcMain } from "electron";

import { WORKSPACE_TOOL_IPC_CHANNELS } from "../../shared/workspace-tool-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendWorkspaceToolClient } from "./backend-workspace-tool-client.js";
import { selectWorkspaceRootFolder } from "./workspace-root-dialog.js";
import { WorkspaceRootTokenStore } from "./workspace-root-token-store.js";
import { validateWsId, validateWsRevision } from "./workspace-tool-validation.js";

export function registerWorkspaceToolIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): () => void {
  const client = new BackendWorkspaceToolClient(getConfig);
  const tokenStore = new WorkspaceRootTokenStore();

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.SELECT_ROOT, async () =>
    selectWorkspaceRootFolder(tokenStore)
  );

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.REGISTER_ROOT, async (_evt, raw: unknown) => {
    try {
      if (!raw || typeof raw !== "object") throw new Error("Invalid register payload.");
      const obj = raw as Record<string, unknown>;
      const projectId = validateWsId(obj.project_id, "project_id");
      const token = validateWsId(obj.selection_token, "selection_token");
      const resolved = tokenStore.consume(token);
      const payload: {
        project_id: string;
        workspace_id?: string;
        safe_name: string;
        canonical_path: string;
      } = {
        project_id: projectId,
        safe_name: resolved.safeName,
        canonical_path: resolved.canonicalPath,
      };
      if (typeof obj.workspace_id === "string" && obj.workspace_id.trim()) {
        payload.workspace_id = obj.workspace_id.trim();
      }
      return await client.registerRoot(payload);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Failed to register root." };
    }
  });

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.LIST_ROOTS, async (_evt, query?: { project_id?: string; workspace_id?: string }) =>
    client.listRoots(query)
  );

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.GET_ROOT, async (_evt, rootId: unknown) => {
    try {
      return await client.getRoot(validateWsId(rootId, "rootId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid rootId." };
    }
  });

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.VALIDATE_ROOT, async (_evt, rootId: unknown) => {
    try {
      return await client.validateRoot(validateWsId(rootId, "rootId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid rootId." };
    }
  });

  ipcMain.handle(
    WORKSPACE_TOOL_IPC_CHANNELS.REVOKE_ROOT,
    async (_evt, rootId: unknown, expectedRevision: unknown) => {
      try {
        return await client.revokeRoot(
          validateWsId(rootId, "rootId"),
          validateWsRevision(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid revoke request." };
      }
    }
  );

  ipcMain.handle(
    WORKSPACE_TOOL_IPC_CHANNELS.LIST_PROPOSALS,
    async (_evt, query?: { workspace_root_id?: string; state?: string }) =>
      client.listProposals(query)
  );

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.GET_PROPOSAL, async (_evt, proposalId: unknown) => {
    try {
      return await client.getProposal(validateWsId(proposalId, "proposalId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid proposalId." };
    }
  });

  ipcMain.handle(
    WORKSPACE_TOOL_IPC_CHANNELS.APPROVE_PROPOSAL,
    async (_evt, proposalId: unknown, expectedRevision: unknown) => {
      try {
        return await client.approveProposal(
          validateWsId(proposalId, "proposalId"),
          validateWsRevision(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid approve request." };
      }
    }
  );

  ipcMain.handle(
    WORKSPACE_TOOL_IPC_CHANNELS.REJECT_PROPOSAL,
    async (_evt, proposalId: unknown, expectedRevision: unknown) => {
      try {
        return await client.rejectProposal(
          validateWsId(proposalId, "proposalId"),
          validateWsRevision(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid reject request." };
      }
    }
  );

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.LIST_OPERATIONS, async (_evt, rootId?: unknown) => {
    const valid = typeof rootId === "string" && rootId.trim() ? rootId.trim() : undefined;
    return client.listOperations(valid);
  });

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.GET_OPERATION, async (_evt, opId: unknown) => {
    try {
      return await client.getOperation(validateWsId(opId, "operationId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid operationId." };
    }
  });

  ipcMain.handle(WORKSPACE_TOOL_IPC_CHANNELS.LIST_QUARANTINE, async (_evt, rootId?: unknown) => {
    const valid = typeof rootId === "string" && rootId.trim() ? rootId.trim() : undefined;
    return client.listQuarantine(valid);
  });

  return () => {
    tokenStore.clearAll();
  };
}
