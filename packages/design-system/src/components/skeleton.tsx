import type { HTMLAttributes, ReactElement } from 'react';
import { cn } from '../utils/class-names.js';

type SkeletonVariant = 'text' | 'block' | 'circle';

interface SkeletonProps extends HTMLAttributes<HTMLSpanElement> {
  readonly variant?: SkeletonVariant;
}

/** Decorative loading placeholder. Always aria-hidden. */
export function Skeleton({
  variant = 'block',
  className,
  ...rest
}: SkeletonProps): ReactElement {
  return (
    <span
      aria-hidden="true"
      className={cn('sov-skeleton', `sov-skeleton--${variant}`, className)}
      {...rest}
    />
  );
}
