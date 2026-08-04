import type { ReactElement } from 'react';

interface ProductMarkProps {
  readonly expanded: boolean;
}

/**
 * Product identity mark for the sidebar.
 * Uses text/SVG only — no external image, no downloaded asset.
 * Readable in both expanded and collapsed sidebar states.
 */
export function ProductMark({ expanded }: ProductMarkProps): ReactElement {
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--space-3)',
        minHeight: '40px',
        overflow: 'hidden',
      }}
    >
      {/* Monogram */}
      <div
        aria-hidden="true"
        style={{
          width: '32px',
          height: '32px',
          minWidth: '32px',
          borderRadius: 'var(--radius-sm)',
          background: 'linear-gradient(135deg, var(--color-accent) 0%, #5b3df5 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#fff',
          fontSize: '0.875rem',
          fontWeight: 700,
          letterSpacing: '-0.01em',
        }}
      >
        S
      </div>

      {/* Name — visible only in expanded state */}
      {expanded && (
        <div
          style={{
            overflow: 'hidden',
            whiteSpace: 'nowrap',
          }}
        >
          <div
            style={{
              fontSize: '0.875rem',
              fontWeight: 600,
              color: 'var(--color-text-primary)',
              lineHeight: 1.2,
            }}
          >
            Sovereign
          </div>
          <div
            style={{
              fontSize: '0.6875rem',
              color: 'var(--color-text-muted)',
              lineHeight: 1.2,
            }}
          >
            AI Studio
          </div>
        </div>
      )}
    </div>
  );
}
