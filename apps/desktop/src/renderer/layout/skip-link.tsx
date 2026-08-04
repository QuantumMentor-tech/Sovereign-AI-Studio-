import type { ReactElement } from 'react';

export function SkipLink(): ReactElement {
  return (
    <a
      href="#main-content"
      style={{
        position: 'fixed',
        top: '-100%',
        left: 'var(--space-4)',
        zIndex: 9999,
        padding: 'var(--space-2) var(--space-4)',
        background: 'var(--color-accent)',
        color: '#fff',
        fontWeight: 600,
        borderRadius: 'var(--radius-sm)',
        textDecoration: 'none',
        fontSize: '0.875rem',
        transition: 'top var(--motion-fast)',
      }}
      onFocus={(e) => { e.currentTarget.style.top = 'var(--space-2)'; }}
      onBlur={(e) => { e.currentTarget.style.top = '-100%'; }}
    >
      Skip to main content
    </a>
  );
}
