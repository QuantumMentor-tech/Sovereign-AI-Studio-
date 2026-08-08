/**
 * Profile and preferences IPC channel constants — Step 26.
 * Exactly 4 new channels. Final total: 17 IPC channels.
 */
export const ProfileIpcChannels = {
  PROFILE_GET:        'profile:get',
  PROFILE_UPDATE:     'profile:update',
  PREFERENCES_GET:    'preferences:get',
  PREFERENCES_UPDATE: 'preferences:update',
} as const;

export type ProfileIpcChannelValue = typeof ProfileIpcChannels[keyof typeof ProfileIpcChannels];
