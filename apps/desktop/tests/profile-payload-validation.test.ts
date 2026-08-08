/**
 * Profile payload validation — Step 26.
 */
import { describe, it, expect } from 'vitest';
import {
  validateProfileUpdateRequest,
  validatePreferencesPatchRequest,
} from '../src/main/profile/profile-payload-validation.js';

describe('validateProfileUpdateRequest', () => {
  it('accepts valid request', () => {
    const result = validateProfileUpdateRequest({
      display_name: 'Alice',
      preferred_name: 'Al',
      locale: 'en-US',
      time_zone: 'America/New_York',
      expected_revision: 1,
    });
    expect(result.display_name).toBe('Alice');
    expect(result.locale).toBe('en-US');
  });

  it('requires expected_revision', () => {
    expect(() => validateProfileUpdateRequest({ locale: 'en', time_zone: 'UTC' })).toThrow();
  });

  it('rejects non-object', () => {
    expect(() => validateProfileUpdateRequest('string')).toThrow();
    expect(() => validateProfileUpdateRequest(null)).toThrow();
  });

  it('trims display name', () => {
    const result = validateProfileUpdateRequest({
      display_name: '  Alice  ',
      locale: 'en',
      time_zone: 'UTC',
      expected_revision: 1,
    });
    expect(result.display_name).toBe('Alice');
  });

  it('converts empty display name to null', () => {
    const result = validateProfileUpdateRequest({
      display_name: '   ',
      locale: 'en',
      time_zone: 'UTC',
      expected_revision: 1,
    });
    expect(result.display_name).toBeNull();
  });

  it('rejects display name over 80 chars', () => {
    expect(() => validateProfileUpdateRequest({
      display_name: 'x'.repeat(81),
      locale: 'en',
      time_zone: 'UTC',
      expected_revision: 1,
    })).toThrow();
  });

  it('rejects invalid locale', () => {
    expect(() => validateProfileUpdateRequest({
      locale: 'bad locale with spaces',
      time_zone: 'UTC',
      expected_revision: 1,
    })).toThrow();
  });
});

describe('validatePreferencesPatchRequest', () => {
  it('accepts minimal request', () => {
    const result = validatePreferencesPatchRequest({ expected_revision: 1 });
    expect(result.expected_revision).toBe(1);
  });

  it('accepts all valid fields', () => {
    const result = validatePreferencesPatchRequest({
      onboarding_completed: true,
      sidebar_collapsed: false,
      restore_last_route: true,
      last_route_id: 'home',
      motion_preference: 'reduced',
      expected_revision: 2,
    });
    expect(result.onboarding_completed).toBe(true);
    expect(result.motion_preference).toBe('reduced');
  });

  it('rejects invalid motion preference', () => {
    expect(() => validatePreferencesPatchRequest({
      motion_preference: 'dark',
      expected_revision: 1,
    })).toThrow();
  });

  it('rejects unknown route', () => {
    expect(() => validatePreferencesPatchRequest({
      last_route_id: 'unknown-page',
      expected_revision: 1,
    })).toThrow();
  });

  it('rejects route with slash', () => {
    expect(() => validatePreferencesPatchRequest({
      last_route_id: '/home',
      expected_revision: 1,
    })).toThrow();
  });
});
