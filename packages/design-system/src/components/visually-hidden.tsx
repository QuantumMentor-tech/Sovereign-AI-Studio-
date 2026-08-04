import type { ReactElement, ReactNode } from 'react';

interface VisuallyHiddenProps {
  readonly children: ReactNode;
  readonly as?: 'span' | 'div' | 'p';
}

/** Renders content visible to assistive technology but hidden visually. */
export function VisuallyHidden({ children, as: Tag = 'span' }: VisuallyHiddenProps): ReactElement {
  return (
    <Tag
      style={{
        position: 'absolute',
        width: '1px',
        height: '1px',
        padding: '0',
        margin: '-1px',
        overflow: 'hidden',
        clip: 'rect(0,0,0,0)',
        whiteSpace: 'nowrap',
        borderWidth: '0',
      }}
    >
      {children}
    </Tag>
  );
}
