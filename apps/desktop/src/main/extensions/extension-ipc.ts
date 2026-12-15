import fs from "node:fs/promises";
import path from "node:path";
import { dialog, type IpcMain } from "electron";

import { EXTENSION_IPC_CHANNELS } from "../../shared/extension-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendExtensionClient } from "./backend-extension-client.js";
import {
  validateExtensionId,
  validateExtensionRevision,
} from "./extension-validation.js";
import { PluginPackageTokenStore } from "./plugin-token-store.js";

export function registerExtensionsIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendExtensionClient(getConfig);
  const tokenStore = new PluginPackageTokenStore();

  ipcMain.handle(EXTENSION_IPC_CHANNELS.GET_POLICIES, () => client.getPolicies());
  ipcMain.handle(EXTENSION_IPC_CHANNELS.LIST_AUDIT, () => client.listAudit());
  ipcMain.handle(EXTENSION_IPC_CHANNELS.LIST_QUARANTINE, () => client.listQuarantine());

  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_LIST_SERVERS, () => client.listMcpServers());
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_REGISTER_SERVER, async (_evt, req: unknown) => {
    if (!req || typeof req !== "object") {
      return { ok: false, error: "Invalid MCP server registration payload." };
    }
    return client.registerMcpServer(req as Record<string, unknown>);
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_GET_SERVER, async (_evt, id: unknown) => {
    try {
      return await client.getMcpServer(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_VALIDATE_SERVER, async (_evt, id: unknown) => {
    try {
      return await client.validateMcpServer(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_CONNECT_SERVER, async (_evt, id: unknown) => {
    try {
      return await client.connectMcpServer(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_DISCONNECT_SERVER, async (_evt, id: unknown) => {
    try {
      return await client.disconnectMcpServer(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_ENABLE_SERVER, async (_evt, id: unknown, rev: unknown) => {
    try {
      return await client.enableMcpServer(
        validateExtensionId(id, "serverId"),
        validateExtensionRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid enableServer arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_DISABLE_SERVER, async (_evt, id: unknown, rev: unknown) => {
    try {
      return await client.disableMcpServer(
        validateExtensionId(id, "serverId"),
        validateExtensionRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid disableServer arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_LIST_TOOLS, async (_evt, id: unknown) => {
    try {
      return await client.listMcpTools(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_LIST_RESOURCES, async (_evt, id: unknown) => {
    try {
      return await client.listMcpResources(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.MCP_LIST_PROMPTS, async (_evt, id: unknown) => {
    try {
      return await client.listMcpPrompts(validateExtensionId(id, "serverId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid serverId." };
    }
  });

  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_SELECT_PACKAGE, async () => {
    const picked = await dialog.showOpenDialog({
      title: "Select Sovereign Plugin Package (.sovplugin)",
      properties: ["openFile"],
      filters: [{ name: "Sovereign Plugin", extensions: ["sovplugin"] }],
    });
    if (picked.canceled || picked.filePaths.length === 0) {
      return { ok: false, error: "Selection cancelled." };
    }
    const filePath = picked.filePaths[0];
    const stat = await fs.stat(filePath);
    const issued = tokenStore.issue(filePath, path.basename(filePath), stat.size);
    return { ok: true, data: issued };
  });

  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_INSPECT_PACKAGE, async (_evt, selectionToken: unknown) => {
    try {
      const filePath = tokenStore.resolve(validateExtensionId(selectionToken, "selectionToken"), false);
      const bytes = await fs.readFile(filePath);
      return await client.inspectPluginPackage(bytes.toString("base64"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Failed to inspect package." };
    }
  });

  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_INSTALL_PACKAGE, async (_evt, req: unknown) => {
    try {
      const tok =
        req && typeof req === "object"
          ? (req as { selection_token?: unknown }).selection_token
          : req;
      const filePath = tokenStore.resolve(validateExtensionId(tok, "selectionToken"), true);
      const bytes = await fs.readFile(filePath);
      return await client.installPluginPackage(bytes.toString("base64"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Failed to install package." };
    }
  });

  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_LIST, () => client.listPlugins());
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_GET, async (_evt, id: unknown) => {
    try {
      return await client.getPlugin(validateExtensionId(id, "pluginId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid pluginId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_LIST_VERSIONS, async (_evt, id: unknown) => {
    try {
      return await client.listPluginVersions(validateExtensionId(id, "pluginId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid pluginId." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_ENABLE, async (_evt, id: unknown, req: unknown) => {
    try {
      const rev =
        req && typeof req === "object"
          ? validateExtensionRevision((req as { expected_revision?: unknown }).expected_revision)
          : validateExtensionRevision(req);
      return await client.enablePlugin(validateExtensionId(id, "pluginId"), rev);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid enable arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_DISABLE, async (_evt, id: unknown, rev: unknown) => {
    try {
      return await client.disablePlugin(
        validateExtensionId(id, "pluginId"),
        validateExtensionRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid disable arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_REVOKE, async (_evt, id: unknown, req: unknown) => {
    try {
      const rev =
        req && typeof req === "object"
          ? validateExtensionRevision((req as { expected_revision?: unknown }).expected_revision)
          : validateExtensionRevision(req);
      return await client.revokePlugin(validateExtensionId(id, "pluginId"), rev);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid revoke arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_UPDATE, async (_evt, id: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid update payload.");
      const r = req as { selection_token?: unknown; approve_permission_expansion?: boolean };
      const filePath = tokenStore.resolve(validateExtensionId(r.selection_token, "selectionToken"), true);
      const bytes = await fs.readFile(filePath);
      return await client.updatePlugin(
        validateExtensionId(id, "pluginId"),
        bytes.toString("base64"),
        Boolean(r.approve_permission_expansion)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid update arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_UNINSTALL, async (_evt, id: unknown, req: unknown) => {
    try {
      const rev =
        req && typeof req === "object"
          ? validateExtensionRevision((req as { expected_revision?: unknown }).expected_revision)
          : validateExtensionRevision(req);
      return await client.uninstallPlugin(validateExtensionId(id, "pluginId"), rev);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid uninstall arguments." };
    }
  });
  ipcMain.handle(EXTENSION_IPC_CHANNELS.PLUGIN_GET_PERMISSIONS, async (_evt, id: unknown) => {
    try {
      return await client.getPluginPermissions(validateExtensionId(id, "pluginId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid pluginId." };
    }
  });
}
