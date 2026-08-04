import { forwardRef, type InputHTMLAttributes, type ReactElement, type ReactNode } from 'react';
import type { ComponentSize } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';
import { useFormField } from './form-field.js';

interface TextInputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'size'> {
  readonly size?: ComponentSize;
  readonly invalid?: boolean;
  readonly leadingVisual?: ReactNode;
  readonly trailingVisual?: ReactNode;
}

export const TextInput = forwardRef<HTMLInputElement, TextInputProps>(
  function TextInput(
    {
      size = 'md',
      invalid = false,
      leadingVisual,
      trailingVisual,
      className,
      id,
      'aria-describedby': describedBy,
      'aria-invalid': ariaInvalid,
      ...rest
    },
    ref
  ): ReactElement {
    const field = useFormField();
    const controlId = id ?? field?.controlId;
    const isInvalid = invalid || (field?.isInvalid ?? false);
    const describedByIds = [
      describedBy,
      field?.descriptionId,
      isInvalid ? field?.errorId : undefined,
    ].filter(Boolean).join(' ') || undefined;

    return (
      <div className={cn('sov-text-input-wrapper', `sov-text-input-wrapper--${size}`, className)}>
        {leadingVisual !== undefined && (
          <span className="sov-text-input__visual sov-text-input__visual--leading" aria-hidden="true">
            {leadingVisual}
          </span>
        )}
        <input
          ref={ref}
          id={controlId}
          aria-describedby={describedByIds}
          aria-invalid={isInvalid || ariaInvalid}
          aria-required={field?.isRequired || undefined}
          className={cn(
            'sov-text-input',
            `sov-text-input--${size}`,
            isInvalid && 'sov-text-input--invalid',
            leadingVisual !== undefined && 'sov-text-input--has-leading',
            trailingVisual !== undefined && 'sov-text-input--has-trailing',
          )}
          {...rest}
        />
        {trailingVisual !== undefined && (
          <span className="sov-text-input__visual sov-text-input__visual--trailing" aria-hidden="true">
            {trailingVisual}
          </span>
        )}
      </div>
    );
  }
);
