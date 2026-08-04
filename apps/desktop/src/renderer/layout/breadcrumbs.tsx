import type { ReactElement } from 'react';

interface BreadcrumbsProps {
  readonly pageLabel: string;
}

export function Breadcrumbs({ pageLabel }: BreadcrumbsProps): ReactElement {
  return (
    <nav aria-label="Breadcrumb">
      <ol
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 'var(--space-2)',
          listStyle: 'none',
          margin: 0,
          padding: 0,
          fontSize: '0.8125rem',
          color: 'var(--color-text-muted)',
          flexWrap: 'wrap',
          overflow: 'hidden',
        }}
      >
        <li style={{ whiteSpace: 'nowrap' }}>Sovereign</li>
        <li aria-hidden="true" style={{ userSelect: 'none' }}>/</li>
        <li>
          <span
            aria-current="page"
            style={{
              color: 'var(--color-text-secondary)',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            {pageLabel}
          </span>
        </li>
      </ol>
    </nav>
  );
}
