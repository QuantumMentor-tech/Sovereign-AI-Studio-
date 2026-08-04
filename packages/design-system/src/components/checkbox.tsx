import { forwardRef, type InputHTMLAttributes, type ReactElement } from 'react';
import { cn } from '../utils/class-names.js';

interface CheckboxProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  readonly label: string;
  readonly description?: string;
}

export const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(
  function Checkbox(
    { label, description, className, id, ...rest },
    ref
  ): ReactElement {
    const controlId = id ?? `sov-checkbox-${label.toLowerCase().replace(/\s+/g, '-')}`;

    return (
      <div className={cn('sov-checkbox-wrapper', className)}>
        <input
          ref={ref}
          type="checkbox"
          id={controlId}
          className="sov-checkbox"
          {...rest}
        />
        <div className="sov-checkbox-text">
          <label htmlFor={controlId} className="sov-checkbox__label">
            {label}
          </label>
          {description !== undefined && (
            <p className="sov-checkbox__description">{description}</p>
          )}
        </div>
      </div>
    );
  }
);
