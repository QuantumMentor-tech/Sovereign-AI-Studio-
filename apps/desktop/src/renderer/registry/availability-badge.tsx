/**
 * Availability badge — Step 28. Text-based (not color-only).
 */
import type { ReactElement } from 'react';
import type { RegistryAvailabilityState } from '../../shared/registry-contracts.js';

const LABEL: Record<RegistryAvailabilityState, string> = {
  available: '✓ Available',
  missing:   '⚠ Missing',
  unknown:   '· Unknown',
};

const COLOR: Record<RegistryAvailabilityState, string> = {
  available: 'var(--sov-color-success-text)',
  missing:   'var(--sov-color-warning-text)',
  unknown:   'var(--sov-color-text-tertiary)',
};

export function AvailabilityBadge({ state }: { state: RegistryAvailabilityState }): ReactElement {
  return (
    <span
      style={{ color: COLOR[state], fontSize: 'var(--sov-font-size-100)' }}
      aria-label={`File availability: ${state}`}
    >
      {LABEL[state]}
    </span>
  );
}
