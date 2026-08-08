/**
 * Preferences contracts — Step 26.
 */
import { describe, it, expect } from 'vitest';
import {
  isPreferencesSnapshot, PREFERENCES_ID,
  APPROVED_MOTION_VALUES, APPROVED_ROUTE_IDS, DEFAULT_PREFERENCES,
} from '../src/shared/preferences-contracts.js';

describe('preferences-contracts', () => {
  it('PREFERENCES_ID is local-preferences', () => {
    expect(PREFERENCES_ID).toBe('local-preferences');
  });

  it('APPROVED_MOTION_VALUES contains system, reduced, full', () => {
    expect(APPROVED_MOTION_VALUES).toContain('system');
    expect(APPROVED_MOTION_VALUES).toContain('reduced');
    expect(APPROVED_MOTION_VALUES).toContain('full');
    expect(APPROVED_MOTION_VALUES).toHaveLength(3);
  });

  it('APPROVED_ROUTE_IDS contains home and activity', () => {
    expect(APPROVED_ROUTE_IDS.has('home')).toBe(true);
    expect(APPROVED_ROUTE_IDS.has('activity')).toBe(true);
    expect(APPROVED_ROUTE_IDS.has('settings')).toBe(true);
  });

  it('DEFAULT_PREFERENCES has correct values', () => {
    expect(DEFAULT_PREFERENCES.onboarding_completed).toBe(false);
    expect(DEFAULT_PREFERENCES.sidebar_collapsed).toBe(false);
    expect(DEFAULT_PREFERENCES.restore_last_route).toBe(true);
    expect(DEFAULT_PREFERENCES.last_route_id).toBe('home');
    expect(DEFAULT_PREFERENCES.motion_preference).toBe('system');
  });

  it('isPreferencesSnapshot accepts valid snapshot', () => {
    expect(isPreferencesSnapshot({
      preferences_id: 'local-preferences',
      onboarding_completed: false,
      sidebar_collapsed: false,
      restore_last_route: true,
      last_route_id: 'home',
      motion_preference: 'system',
      revision: 1,
      updated_at: new Date().toISOString(),
    })).toBe(true);
  });

  it('isPreferencesSnapshot rejects invalid', () => {
    expect(isPreferencesSnapshot(null)).toBe(false);
    expect(isPreferencesSnapshot({ preferences_id: 'x' })).toBe(false);
  });

  it('no theme or api_key in default preferences', () => {
    const keys = Object.keys(DEFAULT_PREFERENCES);
    expect(keys).not.toContain('theme');
    expect(keys).not.toContain('api_key');
    expect(keys).not.toContain('provider');
  });
});
