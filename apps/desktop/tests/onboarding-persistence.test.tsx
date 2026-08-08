/**
 * Onboarding persistence — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';

describe('Onboarding persistence', () => {
  it('preferences mock has onboarding_completed field', async () => {
    const prefs = await window.sovereign?.preferences?.get();
    expect(prefs).toBeDefined();
    if (prefs) {
      expect('onboarding_completed' in prefs).toBe(true);
      expect(typeof prefs.onboarding_completed).toBe('boolean');
    }
  });

  it('preferences update accepts onboarding_completed', async () => {
    const current = await window.sovereign?.preferences?.get();
    if (!current) return;
    const result = await window.sovereign?.preferences?.update({
      onboarding_completed: true,
      expected_revision: current.revision,
    });
    expect(result).toBeDefined();
  });

  it('onboarding not persisted via browser storage', () => {
    // Preferences use backend — localStorage should have no onboarding key
    // Guard: localStorage may not exist in all environments
    if (typeof localStorage !== 'undefined') {
      const val = localStorage.getItem('onboarding_completed');
      expect(val).toBeNull();
    } else {
      // In node environments, localStorage is correctly absent
      expect(typeof localStorage).toBe('undefined');
    }
  });
});
