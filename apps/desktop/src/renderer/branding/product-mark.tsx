import type { ReactElement } from 'react';

interface ProductMarkProps {
  readonly expanded: boolean;
}

/**
 * Product identity mark for the sidebar.
 * Uses @sovereign/design-system brand tokens.
 * Temporary implementation mark — see packages/design-system/src/brand/BRAND_ASSET_POLICY.md
 */
export function ProductMark({ expanded }: ProductMarkProps): ReactElement {
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 'var(--sov-space-3)',
        minHeight: '40px',
        overflow: 'hidden',
      }}
    >
      {/* Monogram — temporary implementation mark */}
      <div
        aria-hidden="true"
        style={{
          width: 'var(--sov-brand-mark-size, 2rem)',
          height: 'var(--sov-brand-mark-size, 2rem)',
          minWidth: 'var(--sov-brand-mark-size, 2rem)',
          borderRadius: 'var(--sov-brand-mark-radius, var(--sov-radius-sm))',
          background: 'var(--sov-brand-mark-bg)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'var(--sov-brand-mark-text)',
          fontSize: 'var(--sov-font-size-300)',
          fontWeight: 700,
          letterSpacing: 'var(--sov-letter-spacing-tight)',
          flexShrink: 0,
        }}
      >
        S
      </div>

      {/* Name — visible only when sidebar is expanded */}
      {expanded && (
        <div style={{ overflow: 'hidden', whiteSpace: 'nowrap' }}>
          <div
            style={{
              fontSize: 'var(--sov-font-size-300)',
              fontWeight: 'var(--sov-font-weight-semibold)',
              color: 'var(--sov-color-text-primary)',
              lineHeight: 'var(--sov-line-height-tight)',
            }}
          >
            Sovereign
          </div>
          <div
            style={{
              fontSize: 'var(--sov-font-size-100)',
              color: 'var(--sov-color-text-tertiary)',
              lineHeight: 'var(--sov-line-height-tight)',
            }}
          >
            AI Studio
          </div>
        </div>
      )}
    </div>
  );
}
