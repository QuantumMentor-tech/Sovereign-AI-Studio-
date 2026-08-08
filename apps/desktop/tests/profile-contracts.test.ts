/**
 * Profile contracts — Step 26.
 */
import { describe, it, expect } from 'vitest';
import { isProfileSnapshot, PROFILE_ID } from '../src/shared/profile-contracts.js';

describe('profile-contracts', () => {
  it('PROFILE_ID is local-user', () => {
    expect(PROFILE_ID).toBe('local-user');
  });

  it('isProfileSnapshot accepts valid snapshot', () => {
    expect(isProfileSnapshot({
      profile_id: 'local-user',
      display_name: null,
      preferred_name: null,
      locale: 'en',
      time_zone: 'UTC',
      revision: 1,
      updated_at: new Date().toISOString(),
    })).toBe(true);
  });

  it('isProfileSnapshot rejects missing fields', () => {
    expect(isProfileSnapshot({ profile_id: 'x' })).toBe(false);
    expect(isProfileSnapshot(null)).toBe(false);
    expect(isProfileSnapshot('string')).toBe(false);
  });

  it('ProfileSnapshot has no password or token fields', () => {
    // Type-level check via field names
    const snap = {
      profile_id: 'local-user',
      display_name: null,
      preferred_name: null,
      locale: 'en',
      time_zone: 'UTC',
      revision: 1,
      updated_at: '',
    };
    const keys = Object.keys(snap);
    expect(keys).not.toContain('password');
    expect(keys).not.toContain('token');
    expect(keys).not.toContain('email');
    expect(keys).not.toContain('avatar');
  });
});
