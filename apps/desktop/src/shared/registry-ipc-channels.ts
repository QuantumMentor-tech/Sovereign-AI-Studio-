/**
 * Registry IPC channel constants — Step 28.
 * 7 channels. Step 27 count: 31. Step 28 adds: 7. Final: 38.
 */
export const RegistryIpcChannels = {
  SELECT_SOURCE:  'registry:select-source',
  LIST:           'registry:list',
  CREATE:         'registry:create',
  GET:            'registry:get',
  UPDATE:         'registry:update',
  CHANGE_STATUS:  'registry:change-status',
  REFRESH:        'registry:refresh',
} as const;

export type RegistryIpcChannelValue = typeof RegistryIpcChannels[keyof typeof RegistryIpcChannels];
