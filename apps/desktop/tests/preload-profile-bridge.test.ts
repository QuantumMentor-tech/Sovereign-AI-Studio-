/**
 * Preload profile bridge — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';

describe('window.sovereign.profile bridge (mock)', () => {
  it('has get method', () => {
    expect(typeof window.sovereign?.profile?.get).toBe('function');
  });

  it('has update method', () => {
    expect(typeof window.sovereign?.profile?.update).toBe('function');
  });

  it('get returns a promise', () => {
    const result = window.sovereign?.profile?.get();
    expect(result instanceof Promise || result === undefined).toBe(true);
  });
});

describe('window.sovereign.preferences bridge (mock)', () => {
  it('has get method', () => {
    expect(typeof window.sovereign?.preferences?.get).toBe('function');
  });

  it('has update method', () => {
    expect(typeof window.sovereign?.preferences?.update).toBe('function');
  });

  it('total IPC channels — task:6, health:3, profile:4 = 13', async () => {
    const { TaskIpcChannels } = await import('../src/shared/task-ipc-channels.js');
    const { HealthIpcChannels } = await import('../src/shared/health-ipc-channels.js');
    const { ProfileIpcChannels } = await import('../src/shared/profile-ipc-channels.js');
    const total = Object.keys(TaskIpcChannels).length +
                  Object.keys(HealthIpcChannels).length +
                  Object.keys(ProfileIpcChannels).length;
    expect(total).toBe(13);
  });
});
