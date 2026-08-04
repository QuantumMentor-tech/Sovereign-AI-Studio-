/**
 * Session preference types.
 * Preferences are memory-only — never persisted to storage.
 */

export type InterfaceDensity = 'comfortable' | 'compact';
export type MotionPreference = 'system' | 'reduced';

export interface SessionPreferences {
  readonly interfaceDensity: InterfaceDensity;
  readonly motionPreference: MotionPreference;
  readonly showRuntimeDetails: boolean;
}

export interface SessionPreferenceActions {
  readonly setInterfaceDensity: (value: InterfaceDensity) => void;
  readonly setMotionPreference: (value: MotionPreference) => void;
  readonly setShowRuntimeDetails: (value: boolean) => void;
  readonly resetSessionPreferences: () => void;
}

export interface SessionPreferencesContextValue
  extends SessionPreferences,
    SessionPreferenceActions {}
