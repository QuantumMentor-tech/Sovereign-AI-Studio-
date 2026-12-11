/**
 * Navigation registry — single source of truth for all route metadata.
 * Immutable. No backend required. No runtime generation.
 */

import type {
  NavigationGroup,
  NavigationGroupId,
  NavigationItem,
  NavigationRouteId,
} from './navigation-types.js';

// ---------------------------------------------------------------------------
// Groups
// ---------------------------------------------------------------------------

export const NAVIGATION_GROUPS: readonly NavigationGroup[] = [
  { id: 'primary',     label: 'Navigation',   order: 1 },
  { id: 'development', label: 'Development',  order: 2 },
  { id: 'system',      label: 'System',       order: 3 },
] as const;

// ---------------------------------------------------------------------------
// Routes
// ---------------------------------------------------------------------------

export const NAVIGATION_ITEMS: readonly NavigationItem[] = [
  // ── Primary ───────────────────────────────────────────────────────────────
  {
    id: 'home',
    label: 'Dashboard',
    shortLabel: 'Dashboard',
    description: 'Project overview, readiness status, and quick navigation.',
    group: 'primary',
    iconId: 'home',
    availability: 'available',
    futureOwnerPhase: 3,
    futureOwnerStep: 17,
    breadcrumbLabel: 'Dashboard',
    pageHeading: 'Dashboard',
    pageSummary: 'Sovereign AI Studio readiness, setup, and quick navigation.',
  },
  {
    id: 'workspaces',
    label: 'Workspaces',
    shortLabel: 'Workspaces',
    description: 'Manage project workspaces and contexts.',
    group: 'primary',
    iconId: 'workspaces',
    availability: 'available',
    futureOwnerPhase: 5,
    futureOwnerStep: 27,
    breadcrumbLabel: 'Workspaces',
    pageHeading: 'Workspaces',
    pageSummary: 'Manage projects and workspaces.',
  },
  {
    id: 'agents',
    label: 'Agents',
    shortLabel: 'Agents',
    description: 'Inspect built-in agent definitions and skill manifests.',
    group: 'primary',
    iconId: 'agents',
    availability: 'available',
    futureOwnerPhase: 8,
    futureOwnerStep: 46,
    breadcrumbLabel: 'Agents',
    pageHeading: 'Agents',
    pageSummary: 'Agent Registry and Skill Manifests.',
  },
  {
    id: 'models',
    label: 'Models',
    shortLabel: 'Models',
    description: 'Model, Dataset, and Artifact Registry.',
    group: 'primary',
    iconId: 'models',
    availability: 'available',
    futureOwnerPhase: 5,
    futureOwnerStep: 28,
    breadcrumbLabel: 'Registry',
    pageHeading: 'Model, Dataset, and Artifact Registry',
    pageSummary: 'Register and track local AI assets.',
  },
  {
    id: 'knowledge',
    label: 'Knowledge',
    shortLabel: 'Knowledge',
    description: 'Manage local knowledge collections and memory.',
    group: 'primary',
    iconId: 'knowledge',
    availability: 'placeholder',
    futureOwnerPhase: 8,
    futureOwnerStep: 50,
    breadcrumbLabel: 'Knowledge',
    pageHeading: 'Knowledge',
    pageSummary: 'Knowledge and memory — not yet implemented.',
  },
  {
    id: 'tools',
    label: 'Tools',
    shortLabel: 'Tools',
    description: 'Configure and audit agent tools.',
    group: 'primary',
    iconId: 'tools',
    availability: 'placeholder',
    futureOwnerPhase: 7,
    futureOwnerStep: 44,
    breadcrumbLabel: 'Tools',
    pageHeading: 'Tools',
    pageSummary: 'Tool runtime — not yet implemented.',
  },
  // ── Development ───────────────────────────────────────────────────────────
  {
    id: 'model-lab',
    label: 'Model Lab',
    shortLabel: 'Model Lab',
    description: 'ForgeMind Studio model development and training.',
    group: 'development',
    iconId: 'model-lab',
    availability: 'placeholder',
    futureOwnerPhase: 15,
    futureOwnerStep: 93,
    breadcrumbLabel: 'Model Lab',
    pageHeading: 'Model Lab',
    pageSummary: 'Model Lab integration — not yet implemented.',
  },
  {
    id: 'activity',
    label: 'Activity',
    shortLabel: 'Activity',
    description: 'Local job history and task execution.',
    group: 'development',
    iconId: 'activity',
    availability: 'available',
    futureOwnerPhase: 4,
    futureOwnerStep: 22,
    breadcrumbLabel: 'Activity',
    pageHeading: 'Activity',
    pageSummary: 'Local job execution and task history.',
  },
  // ── System ────────────────────────────────────────────────────────────────
  {
    id: 'settings',
    label: 'Settings',
    shortLabel: 'Settings',
    description: 'Application preferences and configuration.',
    group: 'system',
    iconId: 'settings',
    availability: 'available',
    futureOwnerPhase: 3,
    futureOwnerStep: 17,
    breadcrumbLabel: 'Settings',
    pageHeading: 'Settings',
    pageSummary: 'Session-scoped application preferences.',
  },
] as const;

// ---------------------------------------------------------------------------
// Lookup helpers
// ---------------------------------------------------------------------------

/** All route IDs as a Set for fast membership testing */
export const ROUTE_ID_SET = new Set<NavigationRouteId>(
  NAVIGATION_ITEMS.map((item) => item.id)
);

/** Group lookup map */
export const GROUP_MAP = new Map<NavigationGroupId, NavigationGroup>(
  NAVIGATION_GROUPS.map((g) => [g.id, g])
);

/** Route lookup map */
export const ROUTE_MAP = new Map<NavigationRouteId, NavigationItem>(
  NAVIGATION_ITEMS.map((item) => [item.id, item])
);

/** Items filtered by group, in registry order */
export function getItemsByGroup(groupId: NavigationGroupId): readonly NavigationItem[] {
  return NAVIGATION_ITEMS.filter((item) => item.group === groupId);
}

/** Default route */
export const DEFAULT_ROUTE_ID: NavigationRouteId = 'home';

/** Safe route resolver — returns default when route is unknown */
export function resolveRoute(id: unknown): NavigationRouteId {
  if (typeof id === 'string' && ROUTE_ID_SET.has(id as NavigationRouteId)) {
    return id as NavigationRouteId;
  }
  return DEFAULT_ROUTE_ID;
}
