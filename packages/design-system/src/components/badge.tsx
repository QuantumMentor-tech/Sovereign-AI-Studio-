import type { HTMLAttributes, ReactElement, ReactNode } from 'react';
import type { ComponentSize, StatusIntent } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  readonly intent?: StatusIntent;
  readonly size?: Extract<ComponentSize, 'sm' | 'md'>;
  readonly leadingIcon?: ReactNode;
  readonly children: ReactNode;
}

export function Badge({
  intent = 'neutral',
  size = 'md',
  leadingIcon,
  className,
  children,
  ...rest
}: BadgeProps): ReactElement {
  return (
    <span
      className={cn('sov-badge', `sov-badge--${intent}`, `sov-badge--${size}`, className)}
      {...rest}
    >
      {leadingIcon !== undefined && (
        <span className="sov-badge__icon" aria-hidden="true">{leadingIcon}</span>
      )}
      <span className="sov-badge__label">{children}</span>
    </span>
  );
}
