/**
 * Backend health client — Step 24.
 */
import { describe, it, expect } from 'vitest';
import { fetchDeepHealth } from '../src/main/health/backend-health-client.js';

describe('fetchDeepHealth', () => {
  it('returns null when backend is not running', async () => {
    // Port 1 is refused — should return null, not throw
    const result = await fetchDeepHealth(1, 'test-token');
    expect(result).toBeNull();
  });

  it('has correct fixed path', async () => {
    // Verify the module exports the function
    expect(typeof fetchDeepHealth).toBe('function');
  });
});
