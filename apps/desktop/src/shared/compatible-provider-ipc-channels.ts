/**
 * Typed IPC channel constants for Compatible Providers — Step 42.
 */
export const CompatibleProviderIpcChannels = {
  LIST: 'sovereign:compatible-providers:list',
  CREATE: 'sovereign:compatible-providers:create',
  GET: 'sovereign:compatible-providers:get',
  UPDATE: 'sovereign:compatible-providers:update',
  ARCHIVE: 'sovereign:compatible-providers:archive',
  RESTORE: 'sovereign:compatible-providers:restore',
  SET_CREDENTIAL: 'sovereign:compatible-providers:set-credential',
  TEST: 'sovereign:compatible-providers:test',
  REFRESH_MODELS: 'sovereign:compatible-providers:refresh-models',
  SET_ALLOWLIST: 'sovereign:compatible-providers:set-allowlist',
} as const;
