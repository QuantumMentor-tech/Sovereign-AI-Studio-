/**
 * Profile and preferences payload validation — Step 26.
 * Validates IPC input before forwarding to backend.
 */
import type { ProfileUpdateRequest } from '../../shared/profile-contracts.js';
import type { PreferencesPatchRequest, MotionPreference } from '../../shared/preferences-contracts.js';
import { APPROVED_MOTION_VALUES, APPROVED_ROUTE_IDS } from '../../shared/preferences-contracts.js';

const CONTROL_RE = /[\x00-\x1f\x7f]/;
const LOCALE_RE = /^[a-zA-Z]{2,3}(?:[-_][a-zA-Z0-9]{2,8})*$/;

function validateDisplayName(v: unknown): string | null {
  if (v === null || v === undefined) return null;
  if (typeof v !== 'string') throw new Error('display_name must be a string or null');
  const trimmed = v.trim();
  if (!trimmed) return null;
  if (trimmed.length > 80) throw new Error('display_name must be at most 80 characters');
  if (CONTROL_RE.test(trimmed)) throw new Error('display_name must not contain control characters');
  if (trimmed.includes('\n') || trimmed.includes('\r')) throw new Error('display_name must not contain newlines');
  return trimmed;
}

function validatePreferredName(v: unknown): string | null {
  if (v === null || v === undefined) return null;
  if (typeof v !== 'string') throw new Error('preferred_name must be a string or null');
  const trimmed = v.trim();
  if (!trimmed) return null;
  if (trimmed.length > 50) throw new Error('preferred_name must be at most 50 characters');
  if (CONTROL_RE.test(trimmed)) throw new Error('preferred_name must not contain control characters');
  if (trimmed.includes('\n') || trimmed.includes('\r')) throw new Error('preferred_name must not contain newlines');
  return trimmed;
}

function validateLocale(v: unknown): string {
  if (typeof v !== 'string') throw new Error('locale must be a string');
  const t = v.trim();
  if (!t) throw new Error('locale is required');
  if (t.length > 35) throw new Error('locale must be at most 35 characters');
  if (t.includes('/') || t.includes('\\')) throw new Error('locale must not contain path separators');
  if (CONTROL_RE.test(t)) throw new Error('locale must not contain control characters');
  if (!LOCALE_RE.test(t)) throw new Error('locale must be a valid BCP 47 language tag');
  return t;
}

function validateTimeZone(v: unknown): string {
  if (typeof v !== 'string') throw new Error('time_zone must be a string');
  const t = v.trim();
  if (!t) throw new Error('time_zone is required');
  if (t.length > 100) throw new Error('time_zone must be at most 100 characters');
  return t;
}

export function validateProfileUpdateRequest(raw: unknown): ProfileUpdateRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Profile request must be an object');
  const r = raw as Record<string, unknown>;
  const expected_revision = r['expected_revision'];
  if (typeof expected_revision !== 'number' || !Number.isInteger(expected_revision) || expected_revision < 1) {
    throw new Error('expected_revision must be a positive integer');
  }
  return {
    display_name: validateDisplayName(r['display_name']),
    preferred_name: validatePreferredName(r['preferred_name']),
    locale: validateLocale(r['locale']),
    time_zone: validateTimeZone(r['time_zone']),
    expected_revision,
  };
}

export function validatePreferencesPatchRequest(raw: unknown): PreferencesPatchRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Preferences request must be an object');
  const r = raw as Record<string, unknown>;
  const expected_revision = r['expected_revision'];
  if (typeof expected_revision !== 'number' || !Number.isInteger(expected_revision) || expected_revision < 1) {
    throw new Error('expected_revision must be a positive integer');
  }

  let result: PreferencesPatchRequest = { expected_revision };

  if ('onboarding_completed' in r) {
    if (typeof r['onboarding_completed'] !== 'boolean') throw new Error('onboarding_completed must be boolean');
    result = { ...result, onboarding_completed: r['onboarding_completed'] as boolean };
  }
  if ('sidebar_collapsed' in r) {
    if (typeof r['sidebar_collapsed'] !== 'boolean') throw new Error('sidebar_collapsed must be boolean');
    result = { ...result, sidebar_collapsed: r['sidebar_collapsed'] as boolean };
  }
  if ('restore_last_route' in r) {
    if (typeof r['restore_last_route'] !== 'boolean') throw new Error('restore_last_route must be boolean');
    result = { ...result, restore_last_route: r['restore_last_route'] as boolean };
  }
  if ('last_route_id' in r) {
    const route = r['last_route_id'];
    if (route !== null && typeof route !== 'string') throw new Error('last_route_id must be a string or null');
    if (typeof route === 'string' && !APPROVED_ROUTE_IDS.has(route)) {
      throw new Error(`last_route_id must be a known route ID, got: ${route}`);
    }
    result = { ...result, last_route_id: route as string | null };
  }
  if ('motion_preference' in r) {
    const motion = r['motion_preference'];
    if (!APPROVED_MOTION_VALUES.includes(motion as MotionPreference)) {
      throw new Error(`motion_preference must be one of ${APPROVED_MOTION_VALUES.join(', ')}`);
    }
    result = { ...result, motion_preference: motion as MotionPreference };
  }

  return result;
}
