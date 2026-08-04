/**
 * @sovereign/design-system — Public exports
 * Components, shared types. Internal utilities are not exported.
 */

// ── Shared types ────────────────────────────────────────────────────────────
export type {
  ComponentSize,
  ComponentIntent,
  ControlVariant,
  SurfaceVariant,
  StatusIntent,
  LayoutGap,
  Orientation,
  AlignValue,
  JustifyValue,
  InteractiveState,
} from './types/component-types.js';

// ── Utility ──────────────────────────────────────────────────────────────────
export { VisuallyHidden } from './components/visually-hidden.js';

// ── Layout ───────────────────────────────────────────────────────────────────
export { Stack }    from './components/stack.js';
export { Inline }   from './components/inline.js';
export { Divider }  from './components/divider.js';

// ── Actions ──────────────────────────────────────────────────────────────────
export { Button }     from './components/button.js';
export { IconButton } from './components/icon-button.js';

// ── Surfaces and status ───────────────────────────────────────────────────────
export { Card }        from './components/card.js';
export { Badge }       from './components/badge.js';
export { StatusBadge } from './components/status-badge.js';

// ── Feedback ─────────────────────────────────────────────────────────────────
export { Alert }      from './components/alert.js';
export { Spinner }    from './components/spinner.js';
export { Skeleton }   from './components/skeleton.js';
export { EmptyState } from './components/empty-state.js';

// ── Forms ─────────────────────────────────────────────────────────────────────
export { FormField, useFormField } from './components/form-field.js';
export { TextInput }               from './components/text-input.js';
export { TextArea }                from './components/text-area.js';
export { Select }                  from './components/select.js';
export { Checkbox }                from './components/checkbox.js';
export { Switch }                  from './components/switch.js';

// ── Navigation and disclosure ────────────────────────────────────────────────
export { Tabs }   from './components/tabs.js';
export { Dialog } from './components/dialog.js';
