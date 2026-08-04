/**
 * AccessibilityLiveRegion — reusable polite live region for non-urgent announcements.
 * Used for route changes, reset confirmations, and other approved status messages.
 *
 * Requirements:
 * - Polite announcements only (aria-live="polite")
 * - Atomic updates (aria-atomic="true")
 * - Visually hidden but available to assistive technology
 * - No permanent visible layout
 * - No unsafe HTML
 * - No timer-based repeated announcements
 * - No network or storage behavior
 */

import { useEffect, useRef, type ReactElement } from 'react';

interface AccessibilityLiveRegionProps {
  /** The message to announce. Pass an empty string to clear. */
  readonly message: string;
  /** Stable ID for this live region. Must be unique in the document. */
  readonly id: string;
}

/** Visually-hidden style that remains accessible to screen readers. */
const VISUALLY_HIDDEN: React.CSSProperties = {
  position: 'absolute',
  width: '1px',
  height: '1px',
  padding: 0,
  margin: '-1px',
  overflow: 'hidden',
  clip: 'rect(0, 0, 0, 0)',
  whiteSpace: 'nowrap',
  border: 0,
};

/**
 * Renders a visually-hidden polite live region.
 * The message prop change causes a DOM text update which assistive
 * technology picks up through the aria-live mechanism.
 */
export function AccessibilityLiveRegion({
  message,
  id,
}: AccessibilityLiveRegionProps): ReactElement {
  const ref = useRef<HTMLDivElement>(null);

  // Force re-announcement when the same message is sent twice in a row
  // by briefly clearing and restoring.
  const prevMessage = useRef<string>('');

  useEffect(() => {
    if (!ref.current) return;
    if (message === '') {
      ref.current.textContent = '';
      prevMessage.current = '';
      return;
    }
    if (message === prevMessage.current) {
      // Clear briefly to allow re-announcement
      ref.current.textContent = '';
      const frame = requestAnimationFrame(() => {
        if (ref.current) {
          ref.current.textContent = message;
        }
      });
      return () => cancelAnimationFrame(frame);
    }
    ref.current.textContent = message;
    prevMessage.current = message;
    return undefined;
  }, [message]);

  return (
    <div
      ref={ref}
      id={id}
      role="status"
      aria-live="polite"
      aria-atomic="true"
      aria-relevant="additions text"
      style={VISUALLY_HIDDEN}
      data-sov-live={id}
    />
  );
}
