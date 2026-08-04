import { app, ipcMain } from 'electron';
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';
import { IpcChannels } from '../shared/ipc/channels.js';

/**
 * Build the AppRuntimeInfo response.
 * Returns a fresh, validated, serializable object.
 * Never exposes raw process, environment values, or secrets.
 */
function buildAppRuntimeInfo(): AppRuntimeInfo {
  const versions = process.versions;
  return {
    appName: app.getName(),
    appVersion: app.getVersion(),
    platform: process.platform,
    arch: process.arch,
    electronVersion: versions['electron'] ?? 'unknown',
    chromiumVersion: versions['chrome'] ?? 'unknown',
    nodeVersion: versions['node'] ?? 'unknown',
    isDevelopment: !app.isPackaged,
    backendStatus: 'not-configured',
  };
}

/**
 * Register the approved IPC handlers.
 * Returns a cleanup function to remove handlers on shutdown.
 */
export function registerAppIpc(): () => void {
  const channel = IpcChannels.GET_APP_RUNTIME_INFO;

  // Remove any existing handler before registering (safe during dev restarts)
  ipcMain.removeHandler(channel);

  ipcMain.handle(channel, (_event, ...args) => {
    // Reject unexpected arguments
    if (args.length > 0) {
      throw new Error(`[ipc] Unexpected arguments for ${channel}`);
    }
    return buildAppRuntimeInfo();
  });

  return function cleanup() {
    ipcMain.removeHandler(channel);
  };
}
