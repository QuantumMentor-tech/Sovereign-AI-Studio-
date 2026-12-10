/**
 * Typed IPC channel constants for Step 36: Streaming generation & cancellation.
 * No generic SSE proxy. Electron main owns stream lifecycle.
 */
export const GenerationIpcChannels = {
  START_STREAM: 'generation:start-stream',
  GET: 'generation:get',
  CANCEL: 'generation:cancel',
  EVENT: 'generation:event',
} as const;

export type GenerationIpcChannel =
  (typeof GenerationIpcChannels)[keyof typeof GenerationIpcChannels];
