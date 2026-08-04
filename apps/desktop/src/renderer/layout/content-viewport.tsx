import type { ReactElement, ReactNode } from 'react';

interface ContentViewportProps {
  readonly children: ReactNode;
}

export function ContentViewport({ children }: ContentViewportProps): ReactElement {
  return (
    <main
      id="main-content"
      tabIndex={-1}
      style={{
        flex: 1,
        overflowY: 'auto',
        overflowX: 'hidden',
        padding: 'var(--space-6)',
        outline: 'none',
        minWidth: 0,
      }}
    >
      {children}
    </main>
  );
}
