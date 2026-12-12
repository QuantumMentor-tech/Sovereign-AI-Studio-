import { dialog } from "electron";
import { basename, resolve } from "node:path";

import type { WorkspaceRootSelectionToken } from "../../shared/workspace-root-contracts.js";
import type { WorkspaceRootTokenStore } from "./workspace-root-token-store.js";

export async function selectWorkspaceRootFolder(
  tokenStore: WorkspaceRootTokenStore
): Promise<{ ok: boolean; data?: WorkspaceRootSelectionToken; cancelled?: boolean; error?: string }> {
  const result = await dialog.showOpenDialog({
    title: "Select Workspace Folder",
    properties: ["openDirectory"],
  });
  if (result.canceled || result.filePaths.length !== 1) {
    return { ok: false, cancelled: true };
  }
  const canonical = resolve(result.filePaths[0]!);
  const safeName = basename(canonical) || "workspace";
  const token = tokenStore.issue(canonical, safeName);
  return { ok: true, data: token };
}
