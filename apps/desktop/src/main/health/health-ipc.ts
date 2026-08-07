/**
 * Health IPC registration — Step 24.
 * Channels: health:get, health:refresh, health:changed.
 * No renderer-controlled URL, timeout, or component list.
 */
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent, WebContents } from 'electron';
import { HealthIpcChannels } from '../../shared/health-ipc-channels.js';
import { isSenderApproved } from '../security-policy.js';
import { isHealthSnapshot } from '../../shared/health-contracts.js';
import type { HealthStore } from './health-store.js';
import type { HealthMonitor } from './health-monitor.js';

export function registerHealthIpc(
  store: HealthStore,
  monitor: HealthMonitor,
  getWindows: () => WebContents[],
): () => void {
  // ── health:get ──────────────────────────────────────────────────────────
  ipcMain.removeHandler(HealthIpcChannels.GET);
  ipcMain.handle(HealthIpcChannels.GET, (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (args.length > 0) throw new Error('Unexpected arguments');
    return store.current;
  });

  // ── health:refresh ──────────────────────────────────────────────────────
  ipcMain.removeHandler(HealthIpcChannels.REFRESH);
  ipcMain.handle(HealthIpcChannels.REFRESH, (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (args.length > 0) throw new Error('Unexpected arguments');
    monitor.triggerCheck();
    return store.current;
  });

  // Subscribe to health changes and push to renderer
  monitor.onChanged((snap) => {
    for (const wc of getWindows()) {
      if (!wc.isDestroyed()) {
        wc.send(HealthIpcChannels.CHANGED, snap);
      }
    }
  });

  return function cleanup() {
    ipcMain.removeHandler(HealthIpcChannels.GET);
    ipcMain.removeHandler(HealthIpcChannels.REFRESH);
  };
}
