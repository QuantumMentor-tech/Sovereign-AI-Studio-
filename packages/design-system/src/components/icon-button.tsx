import { forwardRef, type ButtonHTMLAttributes, type ReactElement, type ReactNode } from 'react';
import type { ComponentSize } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

type IconButtonVariant = 'secondary' | 'ghost' | 'danger';

interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  readonly 'aria-label': string;         // required — cannot be empty
  readonly variant?: IconButtonVariant;
  readonly size?: ComponentSize;
  readonly loading?: boolean;
  readonly children: ReactNode;           // the icon element
}

/** Icon-only button — accessible label is required at the TypeScript level. */
export const IconButton = forwardRef<HTMLButtonElement, IconButtonProps>(
  function IconButton(
    {
      variant = 'ghost',
      size = 'md',
      loading = false,
      disabled = false,
      'aria-label': ariaLabel,
      children,
      className,
      type = 'button',
      onClick,
      ...rest
    },
    ref
  ): ReactElement {
    const isDisabledOrLoading = disabled || loading;
    return (
      <button
        ref={ref}
        type={type}
        aria-label={ariaLabel}
        disabled={isDisabledOrLoading}
        aria-busy={loading || undefined}
        onClick={isDisabledOrLoading ? undefined : onClick}
        className={cn(
          'sov-icon-button',
          `sov-icon-button--${variant}`,
          `sov-icon-button--${size}`,
          loading && 'sov-icon-button--loading',
          className
        )}
        {...rest}
      >
        <span aria-hidden="true" className="sov-icon-button__icon">{children}</span>
      </button>
    );
  }
);
