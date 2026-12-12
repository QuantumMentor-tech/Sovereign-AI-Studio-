import type { IpcMain } from "electron";

import { GIT_IPC_CHANNELS } from "../../shared/git-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendGitClient } from "./backend-git-client.js";
import { validateGitId, validateGitRevision } from "./git-validation.js";

export function registerGitIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendGitClient(getConfig);

  ipcMain.handle(GIT_IPC_CHANNELS.DISCOVER_REPOSITORIES, async (_evt, wsId: unknown) => {
    try {
      return await client.discoverRepositories(validateGitId(wsId, "workspaceRootId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid workspaceRootId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.LIST_REPOSITORIES, async (_evt, wsId?: unknown) => {
    const valid = typeof wsId === "string" && wsId.trim() ? wsId.trim() : undefined;
    return client.listRepositories(valid);
  });

  ipcMain.handle(GIT_IPC_CHANNELS.GET_REPOSITORY, async (_evt, id: unknown) => {
    try {
      return await client.getRepository(validateGitId(id, "repositoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid repositoryId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.VALIDATE_REPOSITORY, async (_evt, id: unknown) => {
    try {
      return await client.validateRepository(validateGitId(id, "repositoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid repositoryId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.REVOKE_REPOSITORY, async (_evt, id: unknown, rev: unknown) => {
    try {
      return await client.revokeRepository(validateGitId(id, "repositoryId"), validateGitRevision(rev));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid revoke request." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.GET_STATUS, async (_evt, id: unknown) => {
    try {
      return await client.getStatus(validateGitId(id, "repositoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid repositoryId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.LIST_CHANGES, async (_evt, id: unknown) => {
    try {
      return await client.getStatus(validateGitId(id, "repositoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid repositoryId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.LIST_BRANCHES, async (_evt, id: unknown) => {
    try {
      return await client.listBranches(validateGitId(id, "repositoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid repositoryId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.LIST_HISTORY, async (_evt, id: unknown, query?: { limit?: number }) => {
    try {
      return await client.listHistory(validateGitId(id, "repositoryId"), query?.limit);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid repositoryId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.LIST_PROPOSALS, async (_evt, repoId?: unknown) => {
    const valid = typeof repoId === "string" && repoId.trim() ? repoId.trim() : undefined;
    return client.listProposals(valid);
  });

  ipcMain.handle(GIT_IPC_CHANNELS.GET_PROPOSAL, async (_evt, id: unknown) => {
    try {
      return await client.getProposal(validateGitId(id, "proposalId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid proposalId." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.APPROVE_PROPOSAL, async (_evt, id: unknown, rev: unknown) => {
    try {
      return await client.approveProposal(validateGitId(id, "proposalId"), validateGitRevision(rev));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid approve request." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.REJECT_PROPOSAL, async (_evt, id: unknown, rev: unknown) => {
    try {
      return await client.rejectProposal(validateGitId(id, "proposalId"), validateGitRevision(rev));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid reject request." };
    }
  });

  ipcMain.handle(GIT_IPC_CHANNELS.LIST_OPERATIONS, async (_evt, repoId?: unknown) => {
    const valid = typeof repoId === "string" && repoId.trim() ? repoId.trim() : undefined;
    return client.listOperations(valid);
  });

  ipcMain.handle(GIT_IPC_CHANNELS.GET_OPERATION, async (_evt, id: unknown) => {
    try {
      return await client.getOperation(validateGitId(id, "operationId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid operationId." };
    }
  });
}
