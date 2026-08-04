import type { ReactElement } from 'react';
import type { ComponentSize } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';
import { VisuallyHidden } from './visually-hidden.js';

interface SpinnerProps {
  readonly size?: ComponentSize;
  readonly label?: string;
  readonly className?: string;
}

export function Spinner({
  size = 'md',
  label = 'Loading…',
  className,
}: SpinnerProps): ReactElement {
  return (
    <span
      role="status"
      aria-label={label}
      className={cn('sov-spinner', `sov-spinner--${size}`, className)}
    >
      <span className="sov-spinner__ring" aria-hidden="true" />
      <VisuallyHidden>{label}</VisuallyHidden>
    </span>
  );
}
