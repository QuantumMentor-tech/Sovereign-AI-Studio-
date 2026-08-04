import type { ReactElement } from 'react';

interface NotFoundPageProps {
  readonly routeId?: string;
  readonly onNavigateHome: () => void;
}

export function NotFoundPage({ onNavigateHome }: NotFoundPageProps): ReactElement {
  return (
    <section aria-labelledby="not-found-heading">
      <div
        style={{
          maxWidth: '400px',
          display: 'flex',
          flexDirection: 'column',
          gap: 'var(--space-4)',
        }}
      >
        <h2
          id="not-found-heading"
          style={{
            fontSize: '1.125rem',
            fontWeight: 700,
            color: 'var(--color-text-primary)',
            margin: 0,
          }}
        >
          Page not found
        </h2>
        <p style={{ margin: 0, fontSize: '0.875rem', color: 'var(--color-text-muted)' }}>
          The requested page does not exist or is not available in this version.
        </p>
        <button
          onClick={onNavigateHome}
          style={{
            alignSelf: 'flex-start',
            padding: 'var(--space-2) var(--space-4)',
            background: 'var(--color-accent)',
            color: '#fff',
            border: 'none',
            borderRadius: 'var(--radius-sm)',
            cursor: 'pointer',
            fontSize: '0.875rem',
            fontWeight: 600,
          }}
        >
          Return to Home
        </button>
      </div>
    </section>
  );
}
