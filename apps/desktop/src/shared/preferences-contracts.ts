/**
 * Preferences renderer-facing contracts — Step 26.
 * Approved fields only. No secrets, no theme overrides, no arbitrary keys.
 */

export type MotionPreference = 'system' | 'reduced' | 'full';

export const APPROVED_MOTION_VALUES: readonly MotionPreference[] = ['system', 'reduced', 'full'];

export const APPROVED_ROUTE_IDS = new Set<string>([
  'home', 'workspaces', 'agents', 'models',
  'knowledge', 'tools', 'model-lab', 'activity', 'settings',
]);

export interface PreferencesSnapshot {
  readonly preferences_id: string;
  readonly onboarding_completed: boolean;
  readonly sidebar_collapsed: boolean;
  readonly restore_last_route: boolean;
  readonly last_route_id: string | null;
  readonly motion_preference: MotionPreference;
  readonly revision: number;
  readonly updated_at: string;
}

export interface PreferencesPatchRequest {
  readonly onboarding_completed?: boolean;
  readonly sidebar_collapsed?: boolean;
  readonly restore_last_route?: boolean;
  readonly last_route_id?: string | null;
  readonly motion_preference?: MotionPreference;
  readonly expected_revision: number;
}

export const PREFERENCES_ID = 'local-preferences';

export const DEFAULT_PREFERENCES: Omit<PreferencesSnapshot, 'preferences_id' | 'revision' | 'updated_at'> = {
  onboarding_completed: false,
  sidebar_collapsed: false,
  restore_last_route: true,
  last_route_id: 'home',
  motion_preference: 'system',
};

export function isPreferencesSnapshot(value: unknown): value is PreferencesSnapshot {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v['preferences_id'] === 'string' &&
    typeof v['revision'] === 'number' &&
    typeof v['motion_preference'] === 'string'
  );
}
