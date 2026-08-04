import type { HTMLAttributes, ReactElement, ReactNode } from 'react';
import { cn } from '../utils/class-names.js';

interface EmptyStateProps extends HTMLAttributes<HTMLDivElement> {
  readonly icon?: ReactNode;
  readonly title: string;
  readonly description?: string;
  readonly action?: ReactNode;
  readonly secondaryContent?: ReactNode;
  readonly compact?: boolean;
}

export function EmptyState({
  icon,
  title,
  description,
  action,
  secondaryContent,
  compact = false,
  className,
  ...rest
}: EmptyStateProps): ReactElement {
  return (
    <div
      className={cn('sov-empty-state', compact && 'sov-empty-state--compact', className)}
      {...rest}
    >
      {icon !== undefined && (
        <span className="sov-empty-state__icon" aria-hidden="true">{icon}</span>
      )}
      <h2 className="sov-empty-state__title">{title}</h2>
      {description !== undefined && (
        <p className="sov-empty-state__description">{description}</p>
      )}
      {action !== undefined && (
        <div className="sov-empty-state__action">{action}</div>
      )}
      {secondaryContent !== undefined && (
        <div className="sov-empty-state__secondary">{secondaryContent}</div>
      )}
    </div>
  );
}
