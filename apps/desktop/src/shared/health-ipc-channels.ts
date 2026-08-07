/**
 * Health IPC channel constants — Step 24.
 * Exactly 3 new channels. Final count: 13 total IPC channels.
 */
export const HealthIpcChannels = {
  GET:     'health:get',
  REFRESH: 'health:refresh',
  CHANGED: 'health:changed',
} as const;

export type HealthIpcChannelValue = typeof HealthIpcChannels[keyof typeof HealthIpcChannels];
