/**
 * Preload script — runs in a privileged context before the renderer loads.
 * Exposes ONLY the approved typed bridge via contextBridge.
 *
 * Rules:
 *  - Do NOT expose ipcRenderer directly.
 *  - Do NOT expose process, require, Buffer, or Electron objects.
 *  - Do NOT expose filesystem APIs.
 *  - Do NOT expose shell APIs.
 *  - Do NOT expose environment variables.
 *  - Bridge must be minimal, readonly, typed, and frozen.
 */

import { contextBridge, ipcRenderer } from 'electron';
import { IpcChannels } from '../shared/ipc/channels.js';
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';

/** The public bridge shape exposed on window.sovereign.desktop */
const desktopBridge = Object.freeze({
  /**
   * Request runtime information from the main process.
   * Returns a readonly AppRuntimeInfo object.
   */
  getAppRuntimeInfo: (): Promise<AppRuntimeInfo> =>
    ipcRenderer.invoke(IpcChannels.GET_APP_RUNTIME_INFO) as Promise<AppRuntimeInfo>,
});

contextBridge.exposeInMainWorld('sovereign', {
  desktop: desktopBridge,
});
