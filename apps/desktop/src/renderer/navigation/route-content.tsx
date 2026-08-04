import type { ReactElement } from 'react';
import type { NavigationRouteId } from './navigation-types.js';
import { ROUTE_MAP } from './navigation-registry.js';
import { HomePage } from '../pages/home-page.js';
import { UnavailableFeaturePage } from '../pages/unavailable-feature-page.js';
import { NotFoundPage } from '../pages/not-found-page.js';

interface RouteContentProps {
  readonly activeRouteId: NavigationRouteId;
  readonly onNavigateHome: () => void;
}

/**
 * Resolves the active route to its rendered content.
 * Uses an exhaustive switch. No dynamic imports. No routing dependency.
 */
export function RouteContent({
  activeRouteId,
  onNavigateHome,
}: RouteContentProps): ReactElement {
  const item = ROUTE_MAP.get(activeRouteId);

  if (item === undefined) {
    return <NotFoundPage routeId={activeRouteId} onNavigateHome={onNavigateHome} />;
  }

  switch (activeRouteId) {
    case 'home':
      return <HomePage />;

    case 'workspaces':
    case 'agents':
    case 'models':
    case 'knowledge':
    case 'tools':
    case 'model-lab':
    case 'activity':
    case 'settings':
      return (
        <UnavailableFeaturePage
          heading={item.pageHeading}
          description={item.description}
          futureOwnerPhase={item.futureOwnerPhase}
          futureOwnerStep={item.futureOwnerStep}
        />
      );

    default: {
      // exhaustive check — TypeScript ensures every route is handled
      const _exhaustive: never = activeRouteId;
      return <NotFoundPage routeId={String(_exhaustive)} onNavigateHome={onNavigateHome} />;
    }
  }
}
