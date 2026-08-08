/**
 * Profile IPC channels — Step 26.
 */
import { describe, it, expect } from 'vitest';
import { ProfileIpcChannels } from '../src/shared/profile-ipc-channels.js';

describe('ProfileIpcChannels', () => {
  it('has PROFILE_GET', () => expect(ProfileIpcChannels.PROFILE_GET).toBe('profile:get'));
  it('has PROFILE_UPDATE', () => expect(ProfileIpcChannels.PROFILE_UPDATE).toBe('profile:update'));
  it('has PREFERENCES_GET', () => expect(ProfileIpcChannels.PREFERENCES_GET).toBe('preferences:get'));
  it('has PREFERENCES_UPDATE', () => expect(ProfileIpcChannels.PREFERENCES_UPDATE).toBe('preferences:update'));

  it('has exactly 4 channels', () => {
    expect(Object.keys(ProfileIpcChannels)).toHaveLength(4);
  });

  it('all values are unique', () => {
    const vals = Object.values(ProfileIpcChannels);
    expect(new Set(vals).size).toBe(vals.length);
  });
});
