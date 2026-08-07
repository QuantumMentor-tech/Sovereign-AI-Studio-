/**
 * System Health panel — Step 24.
 * Accessible. Semantic headings. Text-based status. Retryable guidance.
 * No log viewer, no log paths, no log export.
 */
import type { ReactElement } from 'react';
import { Card, Stack, Button } from '@sovereign/design-system';
import { useHealth } from './health-context.js';
import { ComponentHealthRow } from './component-health-row.js';
import { HealthStatusAnnouncer } from './health-status-announcer.js';

const OVERALL_LABEL: Record<string, string> = {
  healthy:          'Healthy',
  degraded:         'Degraded',
  unhealthy:        'Unhealthy',
  unavailable:      'Unavailable',
  'not-configured': 'Not configured',
};

export function SystemHealthPanel(): ReactElement {
  const { health, refresh } = useHealth();
  const overallLabel = OVERALL_LABEL[health.overall_status] ?? health.overall_status;

  // Split into active components and not-configured future capabilities
  const active = health.components.filter(c => c.status !== 'not-configured');
  const future = health.components.filter(c => c.status === 'not-configured');

  return (
    <section aria-labelledby="health-panel-heading">
      <HealthStatusAnnouncer status={health.overall_status} />

      <h3
        id="health-panel-heading"
        style={{
          margin: '0 0 var(--sov-space-4)',
          fontSize: 'var(--sov-font-size-400)',
          fontWeight: 'var(--sov-font-weight-semibold)',
          color: 'var(--sov-color-text-primary)',
        }}
      >
        System Health
      </h3>

      <Card variant="outlined" padding="md">
        <Card.Header>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span
              style={{
                fontSize: 'var(--sov-font-size-300)',
                fontWeight: 'var(--sov-font-weight-semibold)',
                color: health.overall_status === 'healthy'
                  ? 'var(--sov-color-success-text)'
                  : health.overall_status === 'degraded'
                  ? 'var(--sov-color-warning-text)'
                  : 'var(--sov-color-danger-text)',
              }}
              aria-live="polite"
            >
              Overall: {overallLabel}
            </span>
            <Button
              variant="ghost"
              size="sm"
              onClick={refresh}
              aria-label="Refresh health status"
            >
              Refresh Health
            </Button>
          </div>
          {health.checked_at && (
            <p style={{ margin: 'var(--sov-space-1) 0 0', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
              Last checked: {new Date(health.checked_at).toLocaleTimeString()}
            </p>
          )}
        </Card.Header>

        <Card.Body>
          <Stack gap={0}>
            {active.length > 0 && (
              <section aria-labelledby="active-components-heading">
                <h4
                  id="active-components-heading"
                  style={{ margin: '0 0 var(--sov-space-2)', fontSize: 'var(--sov-font-size-200)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-tertiary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}
                >
                  Active Components
                </h4>
                {active.map(c => <ComponentHealthRow key={c.name} component={c} />)}
              </section>
            )}

            {future.length > 0 && (
              <section aria-labelledby="future-capabilities-heading" style={{ marginTop: 'var(--sov-space-4)' }}>
                <h4
                  id="future-capabilities-heading"
                  style={{ margin: '0 0 var(--sov-space-2)', fontSize: 'var(--sov-font-size-200)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-tertiary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}
                >
                  Future Capabilities
                </h4>
                {future.map(c => <ComponentHealthRow key={c.name} component={c} />)}
              </section>
            )}

            {health.last_error != null && (
              <p
                role="alert"
                style={{
                  marginTop: 'var(--sov-space-3)',
                  padding: 'var(--sov-space-2)',
                  fontSize: 'var(--sov-font-size-200)',
                  color: 'var(--sov-color-warning-text)',
                  background: 'var(--sov-color-surface-raised)',
                  borderRadius: 'var(--sov-radius-sm)',
                }}
              >
                {health.last_error}
              </p>
            )}

            <p style={{ marginTop: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
              Health checks run every 30 seconds. Logs are stored locally and never uploaded.
            </p>
          </Stack>
        </Card.Body>
      </Card>
    </section>
  );
}
