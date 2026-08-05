/**
 * Backend IPC registration — Step 20.
 * Registers the three approved backend channels.
 * Validates all senders. Maps internal errors safely.
 * Never exposes token, host, port, PID, raw logs.
 */
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent, BrowserWindow } from 'electron';
import { BackendIpcChannels } from '../../shared/backend-ipc-channels.js';
import type { BackendLifecycleManager } from './backend-lifecycle-manager.js';
import type { BackendStatusSnapshot } from '../../shared/backend-contracts.js';
import { BackendErrorCodes, getSafeMessage } from './backend-errors.js';
import { isSenderApproved } from '../security-policy.js';

/**
 * Register all backend IPC handlers.
 * Returns a cleanup function.
 */
export function registerBackendIpc(
  manager: BackendLifecycleManager,
  getMainWindow: () => BrowserWindow | null,
): () => void {
  // ── backend:get-status ──────────────────────────────────────────────────────
  ipcMain.removeHandler(BackendIpcChannels.GET_STATUS);
  ipcMain.handle(BackendIpcChannels.GET_STATUS, (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) {
      throw new Error('IPC sender not approved');
    }
    if (args.length > 0) throw new Error('Unexpected arguments');
    return manager.status;
  });

  // ── backend:restart ─────────────────────────────────────────────────────────
  ipcMain.removeHandler(BackendIpcChannels.RESTART);
  ipcMain.handle(BackendIpcChannels.RESTART, async (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) {
      throw new Error('IPC sender not approved');
    }
    if (args.length > 0) throw new Error('Unexpected arguments');
    try {
      return await manager.restart();
    } catch (_err) {
      return {
        success: false,
        status: manager.status,
        safeMessage: getSafeMessage(BackendErrorCodes.INTERNAL_ERROR),
      };
    }
  });

  // ── backend:status-changed (push event) ────────────────────────────────────
  const onStatusChanged = (snapshot: BackendStatusSnapshot): void => {
    const win = getMainWindow();
    if (win === null || win.isDestroyed()) return;
    win.webContents.send(BackendIpcChannels.STATUS_CHANGED, snapshot);
  };
  manager.on('status-changed', onStatusChanged);

  return function cleanup() {
    ipcMain.removeHandler(BackendIpcChannels.GET_STATUS);
    ipcMain.removeHandler(BackendIpcChannels.RESTART);
    manager.off('status-changed', onStatusChanged);
  };
}
