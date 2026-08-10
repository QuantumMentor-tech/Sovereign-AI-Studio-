/**
 * Backup and recovery IPC handler registration — Step 30.
 * Thirteen operations. No generic filesystem proxy.
 * All paths resolved main-side. Never echoed to renderer.
 */
import type { BrowserWindow, IpcMainInvokeEvent } from 'electron';
import { BackupRecoveryIpcChannels } from '../../shared/backup-recovery-ipc-channels.js';
import {
  showBackupSaveDialog,
  showExportSaveDialog,
  showImportOpenDialog,
  showRestoreOpenDialog,
} from './backup-dialog-service.js';
import { validateAndConsumeToken, validateConflictResolutions } from './backup-recovery-validation.js';
import { BackendBackupClient } from './backend-backup-client.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerBackupRecoveryIpc(
  ipcMain: Electron.IpcMain,
  getWindow: () => BrowserWindow | null,
  getConfig: GetConfig,
): void {

  function _client(): BackendBackupClient | null {
    const cfg = getConfig();
    if (!cfg) return null;
    return new BackendBackupClient(cfg);
  }

  // ── Dialog operations (no backend call) ──────────────────────────────────

  ipcMain.handle(BackupRecoveryIpcChannels.BACKUP_SELECT_OUTPUT, async () => {
    const win = getWindow();
    if (!win) return { cancelled: true };
    return showBackupSaveDialog(win);
  });

  ipcMain.handle(BackupRecoveryIpcChannels.EXPORT_SELECT_OUTPUT, async () => {
    const win = getWindow();
    if (!win) return { cancelled: true };
    return showExportSaveDialog(win);
  });

  ipcMain.handle(BackupRecoveryIpcChannels.IMPORT_SELECT_INPUT, async () => {
    const win = getWindow();
    if (!win) return { cancelled: true };
    return showImportOpenDialog(win);
  });

  ipcMain.handle(BackupRecoveryIpcChannels.BACKUP_SELECT_INPUT, async () => {
    const win = getWindow();
    if (!win) return { cancelled: true };
    return showBackupSaveDialog(win);
  });

  ipcMain.handle(BackupRecoveryIpcChannels.RECOVERY_SELECT_BACKUP, async () => {
    const win = getWindow();
    if (!win) return { cancelled: true };
    return showRestoreOpenDialog(win);
  });

  // ── Backend-delegating operations ────────────────────────────────────────

  ipcMain.handle(
    BackupRecoveryIpcChannels.BACKUP_CREATE,
    async (_event: IpcMainInvokeEvent, token: unknown, overwriteConfirmed: unknown) => {
      const consumed = validateAndConsumeToken(token, 'backup-output');
      if (!consumed) return { error: 'invalid_token' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.createBackup(
        consumed.absolute_path,
        typeof overwriteConfirmed === 'boolean' ? overwriteConfirmed : false,
      );
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.BACKUP_VALIDATE,
    async (_event: IpcMainInvokeEvent, token: unknown) => {
      const consumed = validateAndConsumeToken(token, 'backup-output');
      if (!consumed) return { error: 'invalid_token' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.validateBackup(consumed.absolute_path);
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.EXPORT_CREATE,
    async (_event: IpcMainInvokeEvent, token: unknown) => {
      const consumed = validateAndConsumeToken(token, 'export-output');
      if (!consumed) return { error: 'invalid_token' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.createExport(consumed.absolute_path);
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.IMPORT_PLAN,
    async (_event: IpcMainInvokeEvent, token: unknown) => {
      const consumed = validateAndConsumeToken(token, 'import-input');
      if (!consumed) return { error: 'invalid_token' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.planImport(consumed.absolute_path);
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.IMPORT_APPLY,
    async (_event: IpcMainInvokeEvent, token: unknown, resolutions: unknown) => {
      const consumed = validateAndConsumeToken(token, 'import-input');
      if (!consumed) return { error: 'invalid_token' };
      const validated = validateConflictResolutions(resolutions);
      if (!validated) return { error: 'invalid_conflict_resolutions' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.applyImport(consumed.absolute_path, validated);
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.RECOVERY_VALIDATE,
    async (_event: IpcMainInvokeEvent, token: unknown) => {
      const consumed = validateAndConsumeToken(token, 'restore-input');
      if (!consumed) return { error: 'invalid_token' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.validateRestore(consumed.absolute_path);
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.RECOVERY_RESTORE,
    async (_event: IpcMainInvokeEvent, token: unknown, confirmed: unknown) => {
      const consumed = validateAndConsumeToken(token, 'restore-input');
      if (!consumed) return { error: 'invalid_token' };
      if (confirmed !== true) return { error: 'restore_not_confirmed' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.applyRestore(consumed.absolute_path, true);
    },
  );

  ipcMain.handle(
    BackupRecoveryIpcChannels.RECOVERY_GET_HISTORY,
    async () => {
      const client = _client();
      if (!client) return [];
      return client.getHistory();
    },
  );
}
