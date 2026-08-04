/**
 * Navigation type definitions.
 * All route and group identifiers are stable string literals.
 */

// ---------------------------------------------------------------------------
// Route identifiers
// ---------------------------------------------------------------------------

export type NavigationRouteId =
  | 'home'
  | 'workspaces'
  | 'agents'
  | 'models'
  | 'knowledge'
  | 'tools'
  | 'model-lab'
  | 'activity'
  | 'settings';

// ---------------------------------------------------------------------------
// Group identifiers
// ---------------------------------------------------------------------------

export type NavigationGroupId = 'primary' | 'development' | 'system';

// ---------------------------------------------------------------------------
// Availability state
// ---------------------------------------------------------------------------

/** available — structural shell ready; placeholder — structural only, feature not yet built; disabled — intentionally not navigable */
export type NavigationAvailability = 'available' | 'placeholder' | 'disabled';

// ---------------------------------------------------------------------------
// Navigation item
// ---------------------------------------------------------------------------

export interface NavigationItem {
  readonly id: NavigationRouteId;
  readonly label: string;
  /** Short label for collapsed sidebar tooltip / aria-label */
  readonly shortLabel: string;
  readonly description: string;
  readonly group: NavigationGroupId;
  readonly iconId: NavigationRouteId | 'collapse' | 'expand' | 'workspace-offline';
  readonly availability: NavigationAvailability;
  /** Phase that will implement this destination */
  readonly futureOwnerPhase: number;
  /** Step that will implement this destination */
  readonly futureOwnerStep: number;
  readonly breadcrumbLabel: string;
  readonly pageHeading: string;
  readonly pageSummary: string;
}

// ---------------------------------------------------------------------------
// Navigation group
// ---------------------------------------------------------------------------

export interface NavigationGroup {
  readonly id: NavigationGroupId;
  readonly label: string;
  /** Ordering position — lower renders first */
  readonly order: number;
}

// ---------------------------------------------------------------------------
// Navigation state
// ---------------------------------------------------------------------------

export interface NavigationState {
  readonly activeRouteId: NavigationRouteId;
  readonly isSidebarExpanded: boolean;
  readonly lastNavigationSource: 'click' | 'keyboard' | 'reset' | 'initial';
}

// ---------------------------------------------------------------------------
// Navigation actions
// ---------------------------------------------------------------------------

export type NavigationAction =
  | { type: 'NAVIGATE'; routeId: NavigationRouteId; source?: 'click' | 'keyboard' }
  | { type: 'COLLAPSE_SIDEBAR' }
  | { type: 'EXPAND_SIDEBAR' }
  | { type: 'TOGGLE_SIDEBAR' }
  | { type: 'RESET_TO_HOME' };
