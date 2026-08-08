/**
 * Sidebar persistence — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';

describe('Sidebar persistence', () => {
  it('preferences has sidebar_collapsed field', async () => {
    const prefs = await window.sovereign?.preferences?.get();
    expect(prefs).toBeDefined();
    if (prefs) {
      expect('sidebar_collapsed' in prefs).toBe(true);
      expect(typeof prefs.sidebar_collapsed).toBe('boolean');
    }
  });

  it('sidebar collapsed can be updated through preferences', async () => {
    const current = await window.sovereign?.preferences?.get();
    if (!current) return;
    const result = await window.sovereign?.preferences?.update({
      sidebar_collapsed: true,
      expected_revision: current.revision,
    });
    expect(result).toBeDefined();
  });
});
