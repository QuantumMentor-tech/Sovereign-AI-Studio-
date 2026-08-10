/**
 * Backup dialog service — Step 30.
 * Electron main owns all file dialogs.
 * Renderer cannot provide paths, extensions, or dialog properties.
 */
import * as path from 'node:path';
import type { BrowserWindow } from 'electron';
import { createBackupToken } from './backup-path-token-store.js';
import type { BackupOperationKind, SafeFilename, DialogCancelledResult } from '../../shared/backup-recovery-contracts.js';

type DialogResult = SafeFilename | DialogCancelledResult;

function _safeBasename(filePath: string): string {
  return path.basename(filePath);
}

export async function showBackupSaveDialog(
  win: BrowserWindow,
): Promise<DialogResult> {
  const { dialog } = await import('electron');
  const result = await dialog.showSaveDialog(win, {
    title: 'Create Backup',
    defaultPath: `sovereign-backup-${Date.now()}.sovbackup`,
    filters: [{ name: 'Sovereign Backup', extensions: ['sovbackup'] }],
  });
  if (result.canceled || !result.filePath) {
    return { cancelled: true };
  }
  const token = createBackupToken('backup-output', result.filePath, false);
  return { safe_name: _safeBasename(result.filePath), token, operation_kind: 'backup-output' };
}

export async function showExportSaveDialog(
  win: BrowserWindow,
): Promise<DialogResult> {
  const { dialog } = await import('electron');
  const result = await dialog.showSaveDialog(win, {
    title: 'Create Portable Export',
    defaultPath: `sovereign-export-${Date.now()}.sovexport`,
    filters: [{ name: 'Sovereign Export', extensions: ['sovexport'] }],
  });
  if (result.canceled || !result.filePath) {
    return { cancelled: true };
  }
  const token = createBackupToken('export-output', result.filePath, false);
  return { safe_name: _safeBasename(result.filePath), token, operation_kind: 'export-output' };
}

export async function showImportOpenDialog(
  win: BrowserWindow,
): Promise<DialogResult> {
  const { dialog } = await import('electron');
  const result = await dialog.showOpenDialog(win, {
    title: 'Select Export File',
    filters: [{ name: 'Sovereign Export', extensions: ['sovexport'] }],
    properties: ['openFile'],
  });
  if (result.canceled || !result.filePaths[0]) {
    return { cancelled: true };
  }
  const token = createBackupToken('import-input', result.filePaths[0], false);
  return { safe_name: _safeBasename(result.filePaths[0]), token, operation_kind: 'import-input' };
}

export async function showRestoreOpenDialog(
  win: BrowserWindow,
): Promise<DialogResult> {
  const { dialog } = await import('electron');
  const result = await dialog.showOpenDialog(win, {
    title: 'Select Backup to Restore',
    filters: [{ name: 'Sovereign Backup', extensions: ['sovbackup'] }],
    properties: ['openFile'],
  });
  if (result.canceled || !result.filePaths[0]) {
    return { cancelled: true };
  }
  const token = createBackupToken('restore-input', result.filePaths[0], false);
  return { safe_name: _safeBasename(result.filePaths[0]), token, operation_kind: 'restore-input' };
}
