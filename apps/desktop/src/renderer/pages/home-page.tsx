import type { ReactElement } from 'react';
import { Card, StatusBadge, Stack } from '@sovereign/design-system';

export function HomePage(): ReactElement {
  return (
    <section aria-labelledby="home-heading">
      <h2
        id="home-heading"
        style={{
          fontSize: 'var(--sov-font-size-400)',
          fontWeight: 'var(--sov-font-weight-semibold)',
          color: 'var(--sov-color-text-secondary)',
          marginBottom: 'var(--sov-space-5)',
        }}
      >
        Desktop Foundation
      </h2>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
          gap: 'var(--sov-space-4)',
          marginBottom: 'var(--sov-space-6)',
        }}
      >
        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                Navigation shell
              </span>
              <StatusBadge intent="available" label="Ready" compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>Phase 3 Step 14</span>
            </Stack>
          </Card.Body>
        </Card>

        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                Desktop renderer
              </span>
              <StatusBadge intent="available" label="Ready" compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>Electron · React · TypeScript</span>
            </Stack>
          </Card.Body>
        </Card>

        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                Python backend
              </span>
              <StatusBadge intent="not-configured" label="Not configured" compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>Phase 4</span>
            </Stack>
          </Card.Body>
        </Card>

        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                Local models
              </span>
              <StatusBadge intent="not-configured" label="Not configured" compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>Phase 5</span>
            </Stack>
          </Card.Body>
        </Card>

        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                Specialist agents
              </span>
              <StatusBadge intent="not-configured" label="Not configured" compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>Phase 6</span>
            </Stack>
          </Card.Body>
        </Card>

        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                Tool runtime
              </span>
              <StatusBadge intent="not-configured" label="Not configured" compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>Phase 7</span>
            </Stack>
          </Card.Body>
        </Card>
      </div>

      <Card variant="raised" padding="md" style={{ maxWidth: '560px' }}>
        <Card.Body>
          <Stack gap={3}>
            <h3
              style={{
                fontSize: 'var(--sov-font-size-300)',
                fontWeight: 'var(--sov-font-weight-semibold)',
                color: 'var(--sov-color-text-primary)',
                margin: 0,
              }}
            >
              What&apos;s implemented
            </h3>
            <p style={{ fontSize: 'var(--sov-font-size-300)', color: 'var(--sov-color-text-muted, var(--sov-color-text-tertiary))', margin: 0 }}>
              The navigation shell, design tokens, and reusable component library are established. All navigation destinations are listed — most are honest placeholders pending their respective implementation phases. The Python backend, models, agents, tools, knowledge, and memory systems are not yet implemented.
            </p>
          </Stack>
        </Card.Body>
      </Card>
    </section>
  );
}
