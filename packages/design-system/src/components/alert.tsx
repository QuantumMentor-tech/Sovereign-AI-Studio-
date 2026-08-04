import type { HTMLAttributes, ReactElement, ReactNode } from 'react';
import type { StatusIntent } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

interface AlertProps extends HTMLAttributes<HTMLDivElement> {
  readonly intent: StatusIntent;
  readonly title?: string;
  readonly icon?: ReactNode;
  readonly action?: ReactNode;
  readonly children: ReactNode;
}

export function Alert({
  intent,
  title,
  icon,
  action,
  children,
  className,
  ...rest
}: AlertProps): ReactElement {
  const role = intent === 'danger' ? 'alert' : 'status';

  return (
    <div
      role={role}
      aria-live={intent === 'danger' ? 'assertive' : 'polite'}
      className={cn('sov-alert', `sov-alert--${intent}`, className)}
      {...rest}
    >
      {icon !== undefined && (
        <span className="sov-alert__icon" aria-hidden="true">{icon}</span>
      )}
      <div className="sov-alert__content">
        {title !== undefined && (
          <p className="sov-alert__title">{title}</p>
        )}
        <div className="sov-alert__body">{children}</div>
      </div>
      {action !== undefined && (
        <div className="sov-alert__action">{action}</div>
      )}
    </div>
  );
}
