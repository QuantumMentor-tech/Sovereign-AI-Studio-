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

interface StackProps extends HTMLAttributes<HTMLDivElement> {
  readonly gap?: LayoutGap;
  readonly align?: AlignValue;
  readonly justify?: JustifyValue;
  readonly children: ReactNode;
}

/** Vertical layout primitive using flex column. */
export function Stack({
  gap = 4,
  align = 'stretch',
  justify = 'start',
  className,
  children,
  style,
  ...rest
}: StackProps): ReactElement {
  return (
    <div
      className={cn('sov-stack', className)}
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: GAP_MAP[gap],
        alignItems: align,
        justifyContent: justify,
        ...style,
      }}
      {...rest}
    >
      {children}
    </div>
  );
}
