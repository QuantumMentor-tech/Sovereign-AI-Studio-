import type { HTMLAttributes, ReactElement } from 'react';
import type { Orientation } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

interface DividerProps extends HTMLAttributes<HTMLHRElement> {
  readonly orientation?: Orientation;
  readonly decorative?: boolean;
}

/** Visual separator using semantic role. */
export function Divider({
  orientation = 'horizontal',
  decorative = false,
  className,
  style,
  ...rest
}: DividerProps): ReactElement {
  return (
    <hr
      role={decorative ? 'none' : 'separator'}
      aria-orientation={orientation}
      className={cn('sov-divider', `sov-divider--${orientation}`, className)}
      style={{
        border: 'none',
        borderTop: orientation === 'horizontal' ? 'var(--sov-border-subtle)' : 'none',
        borderLeft: orientation === 'vertical' ? 'var(--sov-border-subtle)' : 'none',
        margin: orientation === 'horizontal' ? 'var(--sov-space-2) 0' : '0 var(--sov-space-2)',
        alignSelf: 'stretch',
        flexShrink: 0,
        ...style,
      }}
      {...rest}
    />
  );
}
