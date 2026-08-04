import type { HTMLAttributes, ReactElement, ReactNode } from 'react';
import type { AlignValue, JustifyValue, LayoutGap } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

const GAP_MAP: Record<LayoutGap, string> = {
  0: 'var(--sov-space-0)',
  1: 'var(--sov-space-1)',
  2: 'var(--sov-space-2)',
  3: 'var(--sov-space-3)',
  4: 'var(--sov-space-4)',
  5: 'var(--sov-space-5)',
  6: 'var(--sov-space-6)',
  8: 'var(--sov-space-8)',
  10: 'var(--sov-space-10)',
  12: 'var(--sov-space-12)',
};

interface InlineProps extends HTMLAttributes<HTMLDivElement> {
  readonly gap?: LayoutGap;
  readonly align?: AlignValue;
  readonly justify?: JustifyValue;
  readonly wrap?: boolean;
  readonly children: ReactNode;
}

/** Horizontal wrapping layout primitive using flex row. */
export function Inline({
  gap = 4,
  align = 'center',
  justify = 'start',
  wrap = true,
  className,
  children,
  style,
  ...rest
}: InlineProps): ReactElement {
  return (
    <div
      className={cn('sov-inline', className)}
      style={{
        display: 'flex',
        flexDirection: 'row',
        flexWrap: wrap ? 'wrap' : 'nowrap',
        gap: GAP_MAP[gap],
        alignItems: align,
        justifyContent: justify,
        minWidth: 0,
        ...style,
      }}
      {...rest}
    >
      {children}
    </div>
  );
}
