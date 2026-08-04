/**
 * SkipLink — keyboard skip-to-main-content link.
 * Visible only on focus; available to screen readers at all times.
 * Uses design-system tokens; focus visibility works in forced-colors mode.
 */
import type { ReactElement } from 'react';

export function SkipLink(): ReactElement {
  return (
    <a
      href="#main-content"
      className="sov-skip-link"
      onFocus={(e) => { e.currentTarget.setAttribute('data-focused', 'true'); }}
      onBlur={(e) => { e.currentTarget.removeAttribute('data-focused'); }}
    >
      Skip to main content
    </a>
  );
}
