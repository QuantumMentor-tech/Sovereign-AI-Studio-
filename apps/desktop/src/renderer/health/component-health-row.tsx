/**
 * Component health row — Step 24.
 * Accessible. Text-based status (not color-only). Readable at 200% zoom.
 */
import type { ReactElement } from 'react';
import type { ComponentHealthSnapshot, HealthStatus } from '../../shared/health-contracts.js';

const STATUS_LABEL: Record<HealthStatus, string> = {
  healthy:        '✓ Healthy',
  degraded:       '⚠ Degraded',
  unhealthy:      '✕ Unhealthy',
  unavailable:    '— Unavailable',
  'not-configured': '· Not configured',
};

const STATUS_COLOR: Record<HealthStatus, string> = {
  healthy:          'var(--sov-color-success-text)',
  degraded:         'var(--sov-color-warning-text)',
  unhealthy:        'var(--sov-color-danger-text)',
  unavailable:      'var(--sov-color-text-tertiary)',
  'not-configured': 'var(--sov-color-text-tertiary)',
};

interface ComponentHealthRowProps {
  readonly component: ComponentHealthSnapshot;
}

export function ComponentHealthRow({ component }: ComponentHealthRowProps): ReactElement {
  const label = STATUS_LABEL[component.status] ?? component.status;
  const color = STATUS_COLOR[component.status] ?? 'inherit';

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: 'var(--sov-space-4)',
        padding: 'var(--sov-space-1) 0',
        fontSize: 'var(--sov-font-size-200)',
      }}
    >
      <span style={{ color: 'var(--sov-color-text-secondary)', textTransform: 'capitalize' }}>
        {component.name.replace(/-/g, ' ')}
      </span>
      <span style={{ color, fontWeight: 'var(--sov-font-weight-medium)' }} aria-label={`${component.name}: ${label}`}>
        {label}
        {component.message != null && (
          <span
            style={{
              color: 'var(--sov-color-text-tertiary)',
              fontWeight: 'normal',
              marginLeft: 'var(--sov-space-2)',
              fontSize: 'var(--sov-font-size-100)',
            }}
          >
            ({component.message})
          </span>
        )}
      </span>
    </div>
  );
}
