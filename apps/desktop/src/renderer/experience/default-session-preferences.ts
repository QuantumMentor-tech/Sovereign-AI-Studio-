import type { SessionPreferences } from './session-preferences-types.js';

/** Immutable default session preferences. Never mutate this object. */
export const DEFAULT_SESSION_PREFERENCES: Readonly<SessionPreferences> = Object.freeze({
  interfaceDensity: 'comfortable',
  motionPreference: 'system',
  showRuntimeDetails: true,
} satisfies SessionPreferences);
