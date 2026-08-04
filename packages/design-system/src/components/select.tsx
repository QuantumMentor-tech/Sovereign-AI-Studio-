import { forwardRef, type ReactElement, type SelectHTMLAttributes } from 'react';
import { cn } from '../utils/class-names.js';
import { useFormField } from './form-field.js';

interface SelectOption {
  readonly value: string;
  readonly label: string;
  readonly disabled?: boolean;
}

interface SelectProps extends Omit<SelectHTMLAttributes<HTMLSelectElement>, 'children'> {
  readonly options: readonly SelectOption[];
  readonly placeholder?: string;
  readonly invalid?: boolean;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  function Select(
    {
      options,
      placeholder,
      invalid = false,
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
      <select
        ref={ref}
        id={controlId}
        aria-describedby={describedByIds}
        aria-invalid={isInvalid || ariaInvalid}
        aria-required={field?.isRequired || undefined}
        className={cn('sov-select', isInvalid && 'sov-select--invalid', className)}
        {...rest}
      >
        {placeholder !== undefined && (
          <option value="" disabled>
            {placeholder}
          </option>
        )}
        {options.map((opt) => (
          <option key={opt.value} value={opt.value} disabled={opt.disabled}>
            {opt.label}
          </option>
        ))}
      </select>
    );
  }
);
