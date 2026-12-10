/**
 * Typed IPC channel constants for Step 35: Prompt templates, generation presets, and local sessions.
 * No generic backend proxy. No arbitrary runtime arguments.
 */
export const SessionIpcChannels = {
  // Prompt templates (6)
  PROMPT_TEMPLATE_LIST: 'prompt-templates:list',
  PROMPT_TEMPLATE_CREATE: 'prompt-templates:create',
  PROMPT_TEMPLATE_GET: 'prompt-templates:get',
  PROMPT_TEMPLATE_UPDATE: 'prompt-templates:update',
  PROMPT_TEMPLATE_ARCHIVE: 'prompt-templates:archive',
  PROMPT_TEMPLATE_RESTORE: 'prompt-templates:restore',

  // Generation presets (7)
  PRESET_LIST: 'generation-presets:list',
  PRESET_CREATE: 'generation-presets:create',
  PRESET_GET: 'generation-presets:get',
  PRESET_UPDATE: 'generation-presets:update',
  PRESET_ARCHIVE: 'generation-presets:archive',
  PRESET_RESTORE: 'generation-presets:restore',
  PRESET_COMPATIBILITY: 'generation-presets:compatibility',

  // Local generation sessions (9)
  SESSION_LIST: 'sessions:list',
  SESSION_CREATE: 'sessions:create',
  SESSION_GET: 'sessions:get',
  SESSION_UPDATE: 'sessions:update',
  SESSION_ARCHIVE: 'sessions:archive',
  SESSION_RESTORE: 'sessions:restore',
  SESSION_LIST_MESSAGES: 'sessions:list-messages',
  SESSION_CONTEXT_PREVIEW: 'sessions:context-preview',
  SESSION_GENERATE: 'sessions:generate',
} as const;

export type SessionIpcChannel =
  (typeof SessionIpcChannels)[keyof typeof SessionIpcChannels];
