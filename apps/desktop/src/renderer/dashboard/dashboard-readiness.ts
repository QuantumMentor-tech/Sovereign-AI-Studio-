/**
 * Dashboard readiness items — truthful, static baseline (Step 20 updated).
 * The python-backend item now shows live status via the backend context.
 */

export type ReadinessStatus = 'ready' | 'not-configured' | 'disabled' | 'placeholder';

export interface ReadinessItem {
  readonly id: string;
  readonly label: string;
  readonly status: ReadinessStatus;
  readonly description: string;
  readonly ownerPhase: number;
  readonly ownerStep: number;
  readonly navigationRoute?: string;
  /** When true, the readiness grid will use live backend status instead */
  readonly isLiveBackend?: boolean;
}

/** Immutable list of truthful readiness items. */
export const READINESS_ITEMS: readonly ReadinessItem[] = [
  { id: 'desktop-foundation',  label: 'Desktop foundation',    status: 'ready',          description: 'Electron, React, TypeScript shell',    ownerPhase: 3, ownerStep: 13 },
  { id: 'navigation-shell',    label: 'Navigation shell',      status: 'ready',          description: 'Sidebar, routing, workspace layout',    ownerPhase: 3, ownerStep: 14 },
  { id: 'design-system',       label: 'Design system',         status: 'ready',          description: 'Dark theme and design tokens',           ownerPhase: 3, ownerStep: 15 },
  { id: 'component-library',   label: 'Component library',     status: 'ready',          description: '21 reusable React components',           ownerPhase: 3, ownerStep: 16 },
  { id: 'dashboard',           label: 'Dashboard',             status: 'ready',          description: 'Truthful product overview',              ownerPhase: 3, ownerStep: 17, navigationRoute: 'home' },
  { id: 'onboarding',          label: 'Onboarding',            status: 'ready',          description: 'Guided five-step setup flow',            ownerPhase: 3, ownerStep: 17 },
  { id: 'settings',            label: 'Settings',              status: 'ready',          description: 'Session-scoped preferences',             ownerPhase: 3, ownerStep: 17, navigationRoute: 'settings' },
  { id: 'python-backend',      label: 'Python backend',        status: 'not-configured', description: 'AI orchestration service',               ownerPhase: 4, ownerStep: 20, isLiveBackend: true },
  { id: 'local-model-runtime', label: 'Local model runtime',   status: 'not-configured', description: 'Local inference engine',                 ownerPhase: 5, ownerStep: 30 },
  { id: 'external-providers',  label: 'External providers',    status: 'disabled',       description: 'Disabled by default — opt-in',           ownerPhase: 5, ownerStep: 30 },
  { id: 'agents',              label: 'Agents',                status: 'not-configured', description: 'Specialist AI agents',                   ownerPhase: 6, ownerStep: 37 },
  { id: 'memory-knowledge',    label: 'Memory and knowledge',  status: 'not-configured', description: 'Memory, RAG, knowledge collections',     ownerPhase: 8, ownerStep: 50 },
] as const;
