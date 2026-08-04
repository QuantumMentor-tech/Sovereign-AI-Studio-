import { forwardRef, type TextareaHTMLAttributes, type ReactElement } from 'react';
import { cn } from '../utils/class-names.js';
import { useFormField } from './form-field.js';

type ResizePolicy = 'none' | 'vertical' | 'horizontal' | 'both';

interface TextAreaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  readonly invalid?: boolean;
  readonly resize?: ResizePolicy;
  readonly minRows?: number;
}

export const TextArea = forwardRef<HTMLTextAreaElement, TextAreaProps>(
  function TextArea(
    {
      invalid = false,
      resize = 'vertical',
      minRows = 3,
      className,
      id,
      rows,
      style,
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
      <textarea
        ref={ref}
        id={controlId}
        rows={rows ?? minRows}
        aria-describedby={describedByIds}
        aria-invalid={isInvalid || ariaInvalid}
        aria-required={field?.isRequired || undefined}
        className={cn('sov-text-area', isInvalid && 'sov-text-area--invalid', className)}
        style={{ resize, ...style }}
        {...rest}
      />
    );
  }
);
