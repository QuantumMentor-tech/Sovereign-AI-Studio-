/**
 * Profile renderer-facing contracts — Step 26.
 * Strict: display name, preferred name, locale, time zone only.
 * No sensitive identity information is stored here.
 */

export interface ProfileSnapshot {
  readonly profile_id: string;
  readonly display_name: string | null;
  readonly preferred_name: string | null;
  readonly locale: string;
  readonly time_zone: string;
  readonly revision: number;
  readonly updated_at: string;
}

export interface ProfileUpdateRequest {
  readonly display_name?: string | null;
  readonly preferred_name?: string | null;
  readonly locale: string;
  readonly time_zone: string;
  readonly expected_revision: number;
}

export const PROFILE_ID = 'local-user';

export function isProfileSnapshot(value: unknown): value is ProfileSnapshot {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v['profile_id'] === 'string' &&
    typeof v['revision'] === 'number' &&
    typeof v['locale'] === 'string' &&
    typeof v['time_zone'] === 'string'
  );
}
