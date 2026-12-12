import type { IpcMain } from "electron";

import { TOOL_IPC_CHANNELS } from "../../shared/tool-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendToolClient } from "./backend-tool-client.js";
import { validateExpectedRevision, validateToolId } from "./tool-validation.js";

export function registerToolIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendToolClient(getConfig);

  ipcMain.handle(TOOL_IPC_CHANNELS.LIST, async () => client.listTools());

  ipcMain.handle(TOOL_IPC_CHANNELS.GET, async (_evt, toolId: unknown) => {
    try {
      return await client.getTool(validateToolId(toolId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid toolId." };
    }
  });

  ipcMain.handle(TOOL_IPC_CHANNELS.LIST_VERSIONS, async (_evt, toolId: unknown) => {
    try {
      return await client.listVersions(validateToolId(toolId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid toolId." };
    }
  });

  ipcMain.handle(TOOL_IPC_CHANNELS.GET_COMPATIBILITY, async (_evt, toolId: unknown) => {
    try {
      return await client.getCompatibility(validateToolId(toolId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid toolId." };
    }
  });

  ipcMain.handle(
    TOOL_IPC_CHANNELS.ENABLE,
    async (_evt, toolId: unknown, expectedRevision: unknown) => {
      try {
        return await client.enableTool(
          validateToolId(toolId),
          validateExpectedRevision(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid enable request." };
      }
    }
  );

  ipcMain.handle(
    TOOL_IPC_CHANNELS.DISABLE,
    async (_evt, toolId: unknown, expectedRevision: unknown) => {
      try {
        return await client.disableTool(
          validateToolId(toolId),
          validateExpectedRevision(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid disable request." };
      }
    }
  );

  ipcMain.handle(TOOL_IPC_CHANNELS.VALIDATE, async (_evt, toolId: unknown) => {
    try {
      return await client.validateTool(validateToolId(toolId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid toolId." };
    }
  });

  ipcMain.handle(TOOL_IPC_CHANNELS.GET_PROTOCOL, async () => client.getProtocol());

  ipcMain.handle(TOOL_IPC_CHANNELS.GET_REGISTRY_HEALTH, async () => client.getRegistryHealth());

  ipcMain.handle(TOOL_IPC_CHANNELS.GET_INVOCATION, async (_evt, invocationId: unknown) => {
    try {
      return await client.getInvocation(validateToolId(invocationId, "invocationId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid invocationId." };
    }
  });
}
