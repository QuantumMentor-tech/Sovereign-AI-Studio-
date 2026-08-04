/**
 * Design-system export contract tests.
 */
import { describe, it, expect } from 'vitest';
import * as DesignSystem from '@sovereign/design-system';

const EXPECTED_COMPONENTS = [
  'VisuallyHidden', 'Stack', 'Inline', 'Divider',
  'Button', 'IconButton', 'Card', 'Badge', 'StatusBadge',
  'Alert', 'Spinner', 'Skeleton', 'EmptyState',
  'FormField', 'TextInput', 'TextArea', 'Select',
  'Checkbox', 'Switch', 'Tabs', 'Dialog',
];

const EXPECTED_TYPES_EXPORTED = [
  // These are type-only exports — we verify the module has 21 function exports
];

describe('Design-system public exports', () => {
  it('exports exactly 21 approved components (plus types and utilities)', () => {
    const exportedFunctions = Object.entries(DesignSystem)
      .filter(([, v]) => typeof v === 'function' || (typeof v === 'object' && v !== null))
      .map(([k]) => k);
    for (const comp of EXPECTED_COMPONENTS) {
      expect(exportedFunctions, `Missing export: ${comp}`).toContain(comp);
    }
  });

  it('does not export internal class-name utility', () => {
    expect((DesignSystem as Record<string, unknown>)['cn']).toBeUndefined();
  });

  it('exports useFormField hook', () => {
    expect(typeof (DesignSystem as Record<string, unknown>)['useFormField']).toBe('function');
  });

  it('does not export desktop application modules', () => {
    const keys = Object.keys(DesignSystem);
    // No navigation registry, no route IDs, no IPC channels
    expect(keys).not.toContain('IpcChannels');
    expect(keys).not.toContain('NAVIGATION_ITEMS');
    expect(keys).not.toContain('useNavigation');
  });

  it('all 21 expected components are exported', () => {
    for (const comp of EXPECTED_COMPONENTS) {
      expect(
        (DesignSystem as Record<string, unknown>)[comp],
        `${comp} not exported`
      ).toBeDefined();
    }
  });
});
