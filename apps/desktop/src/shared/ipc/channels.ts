/**
 * Stable, namespaced IPC channel definitions.
 * Import from here — never copy channel name strings across modules.
 */

export const IpcChannels = {
  /** Returns AppRuntimeInfo from the main process. No arguments. */
  GET_APP_RUNTIME_INFO: 'sovereign:desktop:get-app-runtime-info',
} as const;

export type IpcChannelKey = keyof typeof IpcChannels;
export type IpcChannelValue = (typeof IpcChannels)[IpcChannelKey];
