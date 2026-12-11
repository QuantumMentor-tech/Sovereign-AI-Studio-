import type { ReactElement } from 'react';
import type { NavigationRouteId } from './navigation-types.js';
import { ROUTE_MAP } from './navigation-registry.js';
import { UnavailableFeaturePage } from '../pages/unavailable-feature-page.js';
import { NotFoundPage } from '../pages/not-found-page.js';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';

// Lazy-load product pages to keep the import graph clean
import { DashboardPage } from '../dashboard/dashboard-page.js';
import { SettingsPage } from '../settings/settings-page.js';
import { ActivityPage } from '../activity/activity-page.js';
import { WorkspacesPage } from '../workspaces/workspaces-page.js';
import { RegistryPage } from '../registry/registry-page.js';
import { AgentRegistryPage } from '../agents/agent-registry-page.js';

interface RouteContentProps {
  readonly activeRouteId: NavigationRouteId;
  readonly onNavigateHome: () => void;
  readonly runtimeInfo?: AppRuntimeInfo | null;
  readonly onNavigate?: (id: NavigationRouteId) => void;
}

/**
 * Resolves the active route to its rendered content.
 * Uses an exhaustive switch. No dynamic imports. No routing dependency.
 */
export function RouteContent({
  activeRouteId,
  onNavigateHome,
  runtimeInfo = null,
  onNavigate,
}: RouteContentProps): ReactElement {
  const item = ROUTE_MAP.get(activeRouteId);

  if (item === undefined) {
    return <NotFoundPage routeId={activeRouteId} onNavigateHome={onNavigateHome} />;
  }

  switch (activeRouteId) {
    case 'home':
      return (
        <DashboardPage
          runtimeInfo={runtimeInfo}
          onNavigate={onNavigate ?? (() => {})}
        />
      );

    case 'settings':
      return <SettingsPage runtimeInfo={runtimeInfo} />;

    case 'activity':
      return <ActivityPage />;

    case 'workspaces':
      return <WorkspacesPage />;

    case 'models':
      return <RegistryPage />;

    case 'agents':
      return <AgentRegistryPage />;

    case 'models':
    case 'knowledge':
    case 'tools':
    case 'model-lab':
      return (
        <UnavailableFeaturePage
          heading={item.pageHeading}
          description={item.description}
          futureOwnerPhase={item.futureOwnerPhase}
          futureOwnerStep={item.futureOwnerStep}
        />
      );

    default: {
      const _exhaustive: never = activeRouteId;
      return <NotFoundPage routeId={String(_exhaustive)} onNavigateHome={onNavigateHome} />;
    }
  }
}
