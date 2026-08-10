/**
 * Hardware IPC channel constants — Step 31.
 * Two channels: get and refresh.
 */
export const HardwareIpcChannels = {
  GET: 'hardware:get',
  REFRESH: 'hardware:refresh',
} as const;

export type HardwareIpcChannel = (typeof HardwareIpcChannels)[keyof typeof HardwareIpcChannels];
