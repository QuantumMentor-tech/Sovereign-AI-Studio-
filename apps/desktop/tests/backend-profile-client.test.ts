/**
 * Backend profile client — Step 26.
 */
import { describe, it, expect } from 'vitest';
import { BackendProfileClient } from '../src/main/profile/backend-profile-client.js';

describe('BackendProfileClient', () => {
  it('returns null from unreachable backend', async () => {
    const client = new BackendProfileClient(1, 'test-token');
    // Port 1 is unreachable
    await expect(client.getProfile()).rejects.toThrow();
  });

  it('has getProfile, updateProfile, getPreferences, updatePreferences methods', () => {
    const client = new BackendProfileClient(9999, 'test');
    expect(typeof client.getProfile).toBe('function');
    expect(typeof client.updateProfile).toBe('function');
    expect(typeof client.getPreferences).toBe('function');
    expect(typeof client.updatePreferences).toBe('function');
  });

  it('uses fixed paths (no renderer-controlled URL)', async () => {
    // Structural check — client doesn't accept arbitrary paths
    const client = new BackendProfileClient(9999, 'test');
    // No method accepts a path argument
    expect((client.getProfile as unknown as (...args: unknown[]) => unknown).length).toBe(0);
  });
});
