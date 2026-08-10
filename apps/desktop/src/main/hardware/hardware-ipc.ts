/**
 * Hardware IPC handler registration — Step 31.
 * Two channels: hardware:get and hardware:refresh.
 * Renderer provides no probe options. No paths. No executable names.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { HardwareIpcChannels } from '../../shared/hardware-ipc-channels.js';
import { BackendHardwareClient } from './backend-hardware-client.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerHardwareIpc(
  ipcMain: Electron.IpcMain,
  getConfig: GetConfig,
): void {
  function _client(): BackendHardwareClient | null {
    const cfg = getConfig();
    if (!cfg) return null;
    return new BackendHardwareClient(cfg);
  }

  ipcMain.handle(
    HardwareIpcChannels.GET,
    async (_event: IpcMainInvokeEvent) => {
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      try {
        return await client.getCapabilities();
      } catch {
        return { error: 'hardware_unavailable' };
      }
    },
  );

  ipcMain.handle(
    HardwareIpcChannels.REFRESH,
    async (_event: IpcMainInvokeEvent) => {
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      try {
        return await client.refreshCapabilities();
      } catch {
        return { error: 'hardware_refresh_failed' };
      }
    },
  );
}
