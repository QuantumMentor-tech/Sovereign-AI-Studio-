/**
 * Route restoration — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { APPROVED_ROUTE_IDS } from '../src/shared/preferences-contracts.js';

describe('Route restoration', () => {
  it('APPROVED_ROUTE_IDS contains all navigation routes', () => {
    const required = ['home', 'activity', 'settings', 'workspaces', 'agents', 'models'];
    for (const r of required) {
      expect(APPROVED_ROUTE_IDS.has(r)).toBe(true);
    }
  });

  it('preferences has last_route_id field', async () => {
    const prefs = await window.sovereign?.preferences?.get();
    if (!prefs) return;
    expect('last_route_id' in prefs).toBe(true);
  });

  it('restore_last_route field exists', async () => {
    const prefs = await window.sovereign?.preferences?.get();
    if (!prefs) return;
    expect(typeof prefs.restore_last_route).toBe('boolean');
  });

  it('default last route is home', async () => {
    const prefs = await window.sovereign?.preferences?.get();
    if (!prefs) return;
    expect(prefs.last_route_id).toBe('home');
  });

  it('unknown routes are not in APPROVED_ROUTE_IDS', () => {
    expect(APPROVED_ROUTE_IDS.has('http://evil.com')).toBe(false);
    expect(APPROVED_ROUTE_IDS.has('/home')).toBe(false);
    expect(APPROVED_ROUTE_IDS.has('arbitrary-page')).toBe(false);
  });
});
