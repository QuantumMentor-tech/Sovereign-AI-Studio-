/**
 * Approved backend IPC channel constants for Step 20.
 * Import from here — never duplicate channel strings across modules.
 * These are the only approved backend channels.
 */

export const BackendIpcChannels = {
  /** Renderer → Main: returns current sanitized backend status snapshot */
  GET_STATUS: 'backend:get-status',
  /** Renderer → Main: trigger controlled backend restart */
  RESTART: 'backend:restart',
  /** Main → Renderer: push sanitized status updates */
  STATUS_CHANGED: 'backend:status-changed',
} as const;

export type BackendIpcChannelKey = keyof typeof BackendIpcChannels;
export type BackendIpcChannelValue = (typeof BackendIpcChannels)[BackendIpcChannelKey];
