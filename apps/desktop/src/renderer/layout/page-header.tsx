import type { ReactElement } from 'react';
import { Breadcrumbs } from './breadcrumbs.js';

interface PageHeaderProps {
  readonly heading: string;
  readonly summary: string;
  readonly breadcrumbLabel: string;
}

export function PageHeader({ heading, summary, breadcrumbLabel }: PageHeaderProps): ReactElement {
  return (
    <div
      style={{
        padding: 'var(--space-5) var(--space-6) var(--space-4)',
        borderBottom: '1px solid var(--color-border)',
        background: 'var(--color-bg)',
        flexShrink: 0,
      }}
    >
      <Breadcrumbs pageLabel={breadcrumbLabel} />
      <h1
        style={{
          margin: 'var(--space-2) 0 var(--space-1)',
          fontSize: '1.25rem',
          fontWeight: 700,
          color: 'var(--color-text-primary)',
        }}
      >
        {heading}
      </h1>
      <p style={{ margin: 0, fontSize: '0.875rem', color: 'var(--color-text-muted)' }}>
        {summary}
      </p>
    </div>
  );
}
