/**
 * Typed IPC channel constants for Unified External LLM Providers — Step 38.
 */
export const ProviderIpcChannels = {
  LIST: 'sovereign:providers:list',
  SET_ENABLED: 'sovereign:providers:set-enabled',
  SET_CREDENTIAL: 'sovereign:providers:set-credential',
  PROBE: 'sovereign:providers:probe',
  LIST_MODELS: 'sovereign:providers:list-models',
  REFRESH_MODELS: 'sovereign:providers:refresh-models',
  GENERATE: 'sovereign:providers:generate',
  CANCEL: 'sovereign:providers:cancel',
  LIST_USAGE: 'sovereign:providers:list-usage',
} as const;
