/**
 * RouteAnnouncer — announces route changes to assistive technology.
 *
 * Requirements:
 * - Accepts the active route ID
 * - Resolves the visible page label from the navigation registry
 * - Announces through a polite live region
 * - Does NOT announce on initial load (until application is ready)
 * - Does NOT announce duplicate consecutive messages
 * - Does NOT expose internal route IDs
 * - Does NOT move visual focus
 * - Supports Dashboard, Settings, placeholders, and not-found state
 * - Remains visually hidden
 */

import { useEffect, useRef, useState, type ReactElement } from 'react';
import type { NavigationRouteId } from '../navigation/navigation-types.js';
import { ROUTE_MAP } from '../navigation/navigation-registry.js';
import { AccessibilityLiveRegion } from './accessibility-live-region.js';

interface RouteAnnouncerProps {
  /** The currently active route ID */
  readonly activeRouteId: NavigationRouteId;
  /** Whether the application is fully ready (skip announcement before ready) */
  readonly appIsReady: boolean;
}

/** Resolve a human-readable announcement from a route ID */
function resolveRouteLabel(routeId: NavigationRouteId): string {
  const item = ROUTE_MAP.get(routeId);
  if (item !== undefined) {
    return `${item.pageHeading} page`;
  }
  // Fallback for any unknown route — do NOT expose the raw ID
  return 'Unknown page';
}

/**
 * Renders a visually-hidden route-change announcer.
 * Must be placed near the root of the application and receive the active route.
 */
export function RouteAnnouncer({
  activeRouteId,
  appIsReady,
}: RouteAnnouncerProps): ReactElement {
  const [announcement, setAnnouncement] = useState('');
  const isFirst = useRef(true);
  const prevRouteId = useRef<NavigationRouteId | null>(null);

  useEffect(() => {
    // Skip announcements until the app is ready
    if (!appIsReady) return;

    // Skip the very first render after ready (page is already announced by title)
    if (isFirst.current) {
      isFirst.current = false;
      prevRouteId.current = activeRouteId;
      return;
    }

    // Skip if the route hasn't actually changed
    if (activeRouteId === prevRouteId.current) return;

    prevRouteId.current = activeRouteId;
    const label = resolveRouteLabel(activeRouteId);
    setAnnouncement(label);
  }, [activeRouteId, appIsReady]);

  return (
    <AccessibilityLiveRegion
      id="route-announcer"
      message={announcement}
    />
  );
}
