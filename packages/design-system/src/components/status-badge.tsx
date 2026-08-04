import type { HTMLAttributes, ReactElement } from 'react';
import { cn } from '../utils/class-names.js';

type StatusBadgeIntent =
  | 'available'
  | 'offline'
  | 'not-configured'
  | 'placeholder'
  | 'success'
  | 'warning'
  | 'danger';

interface StatusBadgeProps extends HTMLAttributes<HTMLSpanElement> {
  readonly intent: StatusBadgeIntent;
  readonly label: string;
  readonly compact?: boolean;
}

/** Communicates operational state through text + dot indicator. Never color alone. */
export function StatusBadge({
  intent,
  label,
  compact = false,
  className,
  ...rest
}: StatusBadgeProps): ReactElement {
  return (
    <span
      className={cn(
        'sov-status-badge',
        `sov-status-badge--${intent}`,
        compact && 'sov-status-badge--compact',
        className
      )}
      {...rest}
    >
      {/* Shape indicator — not the only signal */}
      <span className="sov-status-badge__dot" aria-hidden="true" />
      <span className="sov-status-badge__label">{label}</span>
    </span>
  );
}
