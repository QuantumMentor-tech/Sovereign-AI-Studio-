import { forwardRef, type InputHTMLAttributes, type ReactElement } from 'react';
import { cn } from '../utils/class-names.js';

interface SwitchProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  readonly label: string;
  readonly description?: string;
}

/** Switch uses accessible checkbox semantics. State communicated via text + visual indicator. */
export const Switch = forwardRef<HTMLInputElement, SwitchProps>(
  function Switch(
    { label, description, className, id, checked, ...rest },
    ref
  ): ReactElement {
    const controlId = id ?? `sov-switch-${label.toLowerCase().replace(/\s+/g, '-')}`;
    const stateLabel = checked === true ? ' (on)' : ' (off)';

    return (
      <div className={cn('sov-switch-wrapper', className)}>
        <input
          ref={ref}
          type="checkbox"
          role="switch"
          id={controlId}
          checked={checked}
          aria-checked={checked}
          className="sov-switch"
          {...rest}
        />
        <div className="sov-switch-text">
          <label htmlFor={controlId} className="sov-switch__label">
            {label}
            {/* Hidden state label for clarity */}
            <span className="sov-switch__state-label" aria-live="polite">{stateLabel}</span>
          </label>
          {description !== undefined && (
            <p className="sov-switch__description">{description}</p>
          )}
        </div>
      </div>
    );
  }
);
