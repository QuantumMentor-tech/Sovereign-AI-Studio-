import { forwardRef, type ButtonHTMLAttributes, type ReactElement, type ReactNode } from 'react';
import type { ComponentSize, ControlVariant } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';
import { VisuallyHidden } from './visually-hidden.js';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  readonly variant?: ControlVariant;
  readonly size?: ComponentSize;
  readonly loading?: boolean;
  readonly fullWidth?: boolean;
  readonly leadingIcon?: ReactNode;
  readonly trailingIcon?: ReactNode;
  readonly children: ReactNode;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  function Button(
    {
      variant = 'primary',
      size = 'md',
      loading = false,
      fullWidth = false,
      disabled = false,
      leadingIcon,
      trailingIcon,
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
        disabled={isDisabledOrLoading}
        aria-busy={loading || undefined}
        aria-disabled={isDisabledOrLoading || undefined}
        onClick={isDisabledOrLoading ? undefined : onClick}
        className={cn(
          'sov-button',
          `sov-button--${variant}`,
          `sov-button--${size}`,
          loading && 'sov-button--loading',
          fullWidth && 'sov-button--full-width',
          className
        )}
        {...rest}
      >
        {leadingIcon !== undefined && (
          <span className="sov-button__icon sov-button__icon--leading" aria-hidden="true">
            {leadingIcon}
          </span>
        )}
        <span className="sov-button__label">{children}</span>
        {loading && (
          <span className="sov-button__icon sov-button__icon--loading" aria-hidden="true" />
        )}
        {!loading && trailingIcon !== undefined && (
          <span className="sov-button__icon sov-button__icon--trailing" aria-hidden="true">
            {trailingIcon}
          </span>
        )}
      </button>
    );
  }
);
