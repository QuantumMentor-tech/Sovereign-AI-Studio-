import {
  useEffect,
  useRef,
  useId,
  type DialogHTMLAttributes,
  type ReactElement,
  type ReactNode,
} from 'react';
import type { ComponentSize } from '../types/component-types.js';
import { cn } from '../utils/class-names.js';

interface DialogProps extends Omit<DialogHTMLAttributes<HTMLDialogElement>, 'open'> {
  readonly open: boolean;
  readonly onOpenChange: (open: boolean) => void;
  readonly title: string;
  readonly description?: string;
  readonly size?: ComponentSize;
  readonly closeLabel?: string;
  readonly allowEscapeClose?: boolean;
  readonly footer?: ReactNode;
  readonly children: ReactNode;
}

/** Dialog using the native <dialog> element. Restores focus on close. No portal dependency. */
export function Dialog({
  open,
  onOpenChange,
  title,
  description,
  size = 'md',
  closeLabel = 'Close',
  allowEscapeClose = true,
  footer,
  children,
  className,
  ...rest
}: DialogProps): ReactElement {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const previousFocusRef = useRef<HTMLElement | null>(null);
  const titleId = useId();
  const descId = useId();

  useEffect(() => {
    const el = dialogRef.current;
    if (el === null || el === undefined) return;

    if (open) {
      previousFocusRef.current = document.activeElement as HTMLElement | null;
      try { el.showModal(); } catch { /* jsdom fallback */ }
    } else {
      try { el.close(); } catch { /* jsdom fallback */ }
      previousFocusRef.current?.focus();
    }
  }, [open]);

  function handleCancel(e: React.SyntheticEvent<HTMLDialogElement>): void {
    e.preventDefault();
    if (allowEscapeClose) onOpenChange(false);
  }

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      aria-describedby={description !== undefined ? descId : undefined}
      aria-modal="true"
      onCancel={handleCancel}
      className={cn('sov-dialog', `sov-dialog--${size}`, className)}
      {...rest}
    >
      <div className="sov-dialog__header">
        <h2 id={titleId} className="sov-dialog__title">{title}</h2>
        <button
          type="button"
          aria-label={closeLabel}
          onClick={() => onOpenChange(false)}
          className="sov-dialog__close"
        >
          <span aria-hidden="true">✕</span>
        </button>
      </div>

      {description !== undefined && (
        <p id={descId} className="sov-dialog__description">{description}</p>
      )}

      <div className="sov-dialog__body">{children}</div>

      {footer !== undefined && (
        <div className="sov-dialog__footer">{footer}</div>
      )}
    </dialog>
  );
}

// Required for React.SyntheticEvent reference
import type React from 'react';
