/**
 * Sovereign Design System — Shared Component Types
 * Used across all design-system components.
 * Do not export product-feature or navigation types from here.
 */

/** Three standard control sizes */
export type ComponentSize = 'sm' | 'md' | 'lg';

/** Visual intent for interactive controls */
export type ComponentIntent =
  | 'neutral'
  | 'accent'
  | 'success'
  | 'warning'
  | 'danger'
  | 'info'
  | 'placeholder';

/** Variant for action/button controls */
export type ControlVariant = 'primary' | 'secondary' | 'ghost' | 'danger';

/** Surface appearance variant */
export type SurfaceVariant = 'base' | 'raised' | 'outlined';

/** Intent for status communication */
export type StatusIntent =
  | 'neutral'
  | 'accent'
  | 'success'
  | 'warning'
  | 'danger'
  | 'info'
  | 'placeholder';

/** Layout gap values — map to spacing tokens */
export type LayoutGap = 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 12;

/** Orientation for directional elements */
export type Orientation = 'horizontal' | 'vertical';

/** Alignment along the cross axis */
export type AlignValue = 'start' | 'center' | 'end' | 'stretch';

/** Justification along the main axis */
export type JustifyValue = 'start' | 'center' | 'end' | 'space-between' | 'space-around';

/** Common disabled/loading state */
export interface InteractiveState {
  readonly disabled?: boolean;
  readonly loading?: boolean;
}
