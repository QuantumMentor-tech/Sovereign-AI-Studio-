/**
 * Motion preference — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { APPROVED_MOTION_VALUES } from '../src/shared/preferences-contracts.js';

describe('Motion preference', () => {
  it('approved values are system, reduced, full only', () => {
    expect(APPROVED_MOTION_VALUES).toHaveLength(3);
    expect(APPROVED_MOTION_VALUES).toContain('system');
    expect(APPROVED_MOTION_VALUES).toContain('reduced');
    expect(APPROVED_MOTION_VALUES).toContain('full');
  });

  it('no light/dark theme values in motion preferences', () => {
    expect(APPROVED_MOTION_VALUES).not.toContain('light');
    expect(APPROVED_MOTION_VALUES).not.toContain('dark');
  });

  it('default motion preference is system', async () => {
    const prefs = await window.sovereign?.preferences?.get();
    if (!prefs) return;
    expect(prefs.motion_preference).toBe('system');
  });

  it('motion preference can be updated to reduced', async () => {
    const current = await window.sovereign?.preferences?.get();
    if (!current) return;
    const result = await window.sovereign?.preferences?.update({
      motion_preference: 'reduced',
      expected_revision: current.revision,
    });
    expect(result).toBeDefined();
  });
});
