import { createContext, useContext, useId, type ReactElement, type ReactNode } from 'react';
import { cn } from '../utils/class-names.js';

interface FormFieldContextValue {
  readonly controlId: string;
  readonly descriptionId: string;
  readonly errorId: string;
  readonly isRequired: boolean;
  readonly isInvalid: boolean;
}

const FormFieldContext = createContext<FormFieldContextValue | null>(null);

export function useFormField(): FormFieldContextValue | null {
  return useContext(FormFieldContext);
}

interface FormFieldProps {
  readonly label: string;
  readonly description?: string;
  readonly errorMessage?: string;
  readonly required?: boolean;
  readonly className?: string;
  readonly children: ReactNode;
}

export function FormField({
  label,
  description,
  errorMessage,
  required = false,
  className,
  children,
}: FormFieldProps): ReactElement {
  const id = useId();
  const controlId = `field-control-${id}`;
  const descriptionId = `field-desc-${id}`;
  const errorId = `field-error-${id}`;
  const isInvalid = errorMessage !== undefined && errorMessage.length > 0;

  return (
    <FormFieldContext.Provider value={{ controlId, descriptionId, errorId, isRequired: required, isInvalid }}>
      <div className={cn('sov-field', isInvalid && 'sov-field--invalid', className)}>
        <label htmlFor={controlId} className="sov-field__label">
          {label}
          {required && (
            <span className="sov-field__required" aria-label="required">
              {' '}*
            </span>
          )}
        </label>

        {description !== undefined && (
          <p id={descriptionId} className="sov-field__description">{description}</p>
        )}

        <div className="sov-field__control">{children}</div>

        {isInvalid && (
          <p id={errorId} role="alert" className="sov-field__error">
            {errorMessage}
          </p>
        )}
      </div>
    </FormFieldContext.Provider>
  );
}
