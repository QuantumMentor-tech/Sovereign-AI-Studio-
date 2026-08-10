/**
 * Backup and recovery IPC channel constants — Step 30.
 * Thirteen operations. No generic filesystem proxy.
 */
export const BackupRecoveryIpcChannels = {
  // Full backup
  BACKUP_SELECT_OUTPUT: 'backup:select-output',
  BACKUP_CREATE: 'backup:create',
  BACKUP_SELECT_INPUT: 'backup:select-input',
  BACKUP_VALIDATE: 'backup:validate',

  // Portable export
  EXPORT_SELECT_OUTPUT: 'export:select-output',
  EXPORT_CREATE: 'export:create',

  // Portable import
  IMPORT_SELECT_INPUT: 'import:select-input',
  IMPORT_PLAN: 'import:plan',
  IMPORT_APPLY: 'import:apply',

  // Full restore / recovery
  RECOVERY_SELECT_BACKUP: 'recovery:select-backup',
  RECOVERY_VALIDATE: 'recovery:validate',
  RECOVERY_RESTORE: 'recovery:restore',
  RECOVERY_GET_HISTORY: 'recovery:get-history',
} as const;

export type BackupRecoveryIpcChannel =
  (typeof BackupRecoveryIpcChannels)[keyof typeof BackupRecoveryIpcChannels];
