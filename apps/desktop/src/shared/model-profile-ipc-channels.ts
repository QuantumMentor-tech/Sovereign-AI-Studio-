/**
 * Model profile IPC channel constants — Step 34.
 * Typed operations. No arbitrary runtime arguments.
 */
export const ModelProfileIpcChannels = {
  LIST: 'model-profiles:list',
  CREATE: 'model-profiles:create',
  GET: 'model-profiles:get',
  UPDATE: 'model-profiles:update',
  DUPLICATE: 'model-profiles:duplicate',
  ARCHIVE: 'model-profiles:archive',
  RESTORE: 'model-profiles:restore',
  SET_DEFAULT: 'model-profiles:set-default',
  GET_COMPATIBILITY: 'model-profiles:get-compatibility',
  RECOMMEND: 'model-profiles:recommend',
  TEST: 'model-profiles:test',
  GET_VARIANT: 'model-profiles:get-variant',
  UPDATE_VARIANT: 'model-profiles:update-variant',
  LIST_FAMILIES: 'model-profiles:list-families',
  CREATE_FAMILY: 'model-profiles:create-family',
  GET_FAMILY: 'model-profiles:get-family',
  UPDATE_FAMILY: 'model-profiles:update-family',
  ASSIGN_VARIANT: 'model-profiles:assign-variant',
  GET_MEMORY_ESTIMATE: 'model-profiles:get-memory-estimate',
} as const;

export type ModelProfileIpcChannel =
  (typeof ModelProfileIpcChannels)[keyof typeof ModelProfileIpcChannels];
