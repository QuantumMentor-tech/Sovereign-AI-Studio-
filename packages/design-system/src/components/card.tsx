import type { HTMLAttributes, ReactElement, ReactNode } from 'react';
import type { ComponentSize, SurfaceVariant } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  readonly variant?: SurfaceVariant;
  readonly padding?: ComponentSize;
  readonly children: ReactNode;
}

interface CardHeaderProps extends HTMLAttributes<HTMLDivElement> { readonly children: ReactNode; }
interface CardBodyProps extends HTMLAttributes<HTMLDivElement> { readonly children: ReactNode; }
interface CardFooterProps extends HTMLAttributes<HTMLDivElement> { readonly children: ReactNode; }

function CardHeader({ children, className, ...rest }: CardHeaderProps): ReactElement {
  return <div className={cn('sov-card__header', className)} {...rest}>{children}</div>;
}
function CardBody({ children, className, ...rest }: CardBodyProps): ReactElement {
  return <div className={cn('sov-card__body', className)} {...rest}>{children}</div>;
}
function CardFooter({ children, className, ...rest }: CardFooterProps): ReactElement {
  return <div className={cn('sov-card__footer', className)} {...rest}>{children}</div>;
}

function CardRoot({
  variant = 'base',
  padding = 'md',
  className,
  children,
  ...rest
}: CardProps): ReactElement {
  return (
    <div
      className={cn('sov-card', `sov-card--${variant}`, `sov-card--pad-${padding}`, className)}
      {...rest}
    >
      {children}
    </div>
  );
}

export const Card = Object.assign(CardRoot, {
  Header: CardHeader,
  Body: CardBody,
  Footer: CardFooter,
});
