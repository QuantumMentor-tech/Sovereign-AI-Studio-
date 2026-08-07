/**
 * Health IPC channels — Step 24.
 */
import { describe, it, expect } from 'vitest';
import { HealthIpcChannels } from '../src/shared/health-ipc-channels.js';

describe('HealthIpcChannels', () => {
  it('has GET channel', () => {
    expect(HealthIpcChannels.GET).toBe('health:get');
  });
  it('has REFRESH channel', () => {
    expect(HealthIpcChannels.REFRESH).toBe('health:refresh');
  });
  it('has CHANGED channel', () => {
    expect(HealthIpcChannels.CHANGED).toBe('health:changed');
  });
  it('has exactly 3 channels', () => {
    expect(Object.keys(HealthIpcChannels)).toHaveLength(3);
  });
  it('all values are unique', () => {
    const vals = Object.values(HealthIpcChannels);
    expect(new Set(vals).size).toBe(vals.length);
  });
});
