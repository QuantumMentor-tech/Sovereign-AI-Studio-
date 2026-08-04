import type { ReactElement } from 'react';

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
    <section aria-labelledby="unavailable-heading">
      <div
        style={{
          maxWidth: '480px',
          display: 'flex',
          flexDirection: 'column',
          gap: 'var(--space-4)',
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 'var(--space-2)',
            background: 'var(--color-surface)',
            border: '1px solid var(--color-border)',
            borderRadius: 'var(--radius-sm)',
            padding: 'var(--space-1) var(--space-3)',
            fontSize: '0.75rem',
            color: 'var(--color-text-muted)',
            alignSelf: 'flex-start',
          }}
        >
          Not yet implemented
        </div>

        <h2
          id="unavailable-heading"
          style={{
            fontSize: '1.125rem',
            fontWeight: 700,
            color: 'var(--color-text-primary)',
            margin: 0,
          }}
        >
          {heading}
        </h2>

        <p style={{ margin: 0, fontSize: '0.875rem', color: 'var(--color-text-muted)' }}>
          {description}
        </p>

        <div
          style={{
            background: 'var(--color-surface)',
            border: '1px solid var(--color-border)',
            borderRadius: 'var(--radius-md)',
            padding: 'var(--space-4)',
            fontSize: '0.8125rem',
            color: 'var(--color-text-muted)',
          }}
        >
          <p style={{ margin: '0 0 var(--space-1)' }}>
            <strong style={{ color: 'var(--color-text-secondary)' }}>Navigation shell:</strong>{' '}
            Ready
          </p>
          <p style={{ margin: 0 }}>
            <strong style={{ color: 'var(--color-text-secondary)' }}>Feature implementation:</strong>{' '}
            Phase {futureOwnerPhase}, Step {futureOwnerStep}
          </p>
        </div>
      </div>
    </section>
  );
}
