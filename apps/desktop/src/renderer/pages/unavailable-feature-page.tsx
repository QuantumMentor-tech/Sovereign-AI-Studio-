import type { ReactElement } from 'react';
import { EmptyState, StatusBadge, Card, Stack } from '@sovereign/design-system';

interface UnavailableFeaturePageProps {
  readonly heading: string;
  readonly description: string;
  readonly futureOwnerPhase: number;
  readonly futureOwnerStep: number;
}

export function UnavailableFeaturePage({
  heading,
  description,
  futureOwnerPhase,
  futureOwnerStep,
}: UnavailableFeaturePageProps): ReactElement {
  return (
    <EmptyState
      title={heading}
      description={description}
      secondaryContent={
        <Card variant="outlined" padding="md" style={{ maxWidth: '400px' }}>
          <Card.Body>
            <Stack gap={2}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-3)' }}>
                <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>Navigation shell:</span>
                <StatusBadge intent="available" label="Ready" compact />
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-3)' }}>
                <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>Feature implementation:</span>
                <StatusBadge intent="placeholder" label={`Phase ${futureOwnerPhase}, Step ${futureOwnerStep}`} compact />
              </div>
            </Stack>
          </Card.Body>
        </Card>
      }
    />
  );
}
