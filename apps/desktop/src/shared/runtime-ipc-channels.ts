/**
 * Runtime IPC channel constants — Step 33.
 * Seven operations. No arbitrary executable or flag input.
 */
export const RuntimeIpcChannels = {
  LIST_ADAPTERS: 'runtime:list-adapters',
  PROBE_ADAPTERS: 'runtime:probe-adapters',
  GET_COMPATIBILITY: 'runtime:get-compatibility',
  PREPARE_MODEL: 'runtime:prepare-model',
  GENERATE_ONCE: 'runtime:generate-once',
  STOP: 'runtime:stop',
  GET_STATUS: 'runtime:get-status',
} as const;

export type RuntimeIpcChannel = (typeof RuntimeIpcChannels)[keyof typeof RuntimeIpcChannels];
