import { useEffect, useState, type ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import { useNavigation } from '../navigation/use-navigation.js';
import { ROUTE_MAP } from '../navigation/navigation-registry.js';
import { RouteContent } from '../navigation/route-content.js';
import { Sidebar } from './sidebar.js';
import { WorkspaceHeader } from './workspace-header.js';
import { PageHeader } from './page-header.js';
import { ContentViewport } from './content-viewport.js';
import { StatusBar } from './status-bar.js';
import { SkipLink } from './skip-link.js';
import { RouteAnnouncer } from '../accessibility/route-announcer.js';

interface AppShellProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

export function AppShell({ runtimeInfo }: AppShellProps): ReactElement {
  const { state, navigateTo, toggleSidebar, resetToHome } = useNavigation();
  const activeItem = ROUTE_MAP.get(state.activeRouteId);

  // Application-ready state: true once React has mounted and runtimeInfo has resolved
  const [appIsReady, setAppIsReady] = useState(false);

  useEffect(() => {
    // runtimeInfo resolves to either an object or remains null (IPC error path).
    // Either way, the shell is rendered and the app is considered ready.
    setAppIsReady(true);
  }, [runtimeInfo]);

  // Apply the app-ready marker to the document root when ready
  useEffect(() => {
    if (appIsReady && typeof document !== 'undefined') {
      document.documentElement.setAttribute('data-sov-app-ready', 'true');
    }
  }, [appIsReady]);

  // Update document title on route change
  if (typeof document !== 'undefined') {
    document.title = `${activeItem?.pageHeading ?? 'Page'} | Sovereign AI Studio`;
  }

  return (
    <div
      data-sov-region="app-shell"
      data-sov-app-ready={appIsReady ? 'true' : undefined}
      style={{
        display: 'flex',
        height: '100vh',
        overflow: 'hidden',
        background: 'var(--color-bg)',
        position: 'relative',
      }}
    >
      {/* Route-change live announcer — visually hidden */}
      <RouteAnnouncer
        activeRouteId={state.activeRouteId}
        appIsReady={appIsReady}
      />

      <SkipLink />

      {/* Sidebar */}
      <Sidebar
        activeRouteId={state.activeRouteId}
        isExpanded={state.isSidebarExpanded}
        onNavigate={(id) => navigateTo(id, 'click')}
        onToggle={toggleSidebar}
      />

      {/* Main area */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          flex: 1,
          minWidth: 0,
          overflow: 'hidden',
        }}
      >
        <WorkspaceHeader runtimeInfo={runtimeInfo} />

        <PageHeader
          heading={activeItem?.pageHeading ?? 'Unknown'}
          summary={activeItem?.pageSummary ?? ''}
          breadcrumbLabel={activeItem?.breadcrumbLabel ?? 'Unknown'}
        />

        <ContentViewport>
          <RouteContent
            activeRouteId={state.activeRouteId}
            onNavigateHome={resetToHome}
            runtimeInfo={runtimeInfo}
            onNavigate={(id) => navigateTo(id, 'click')}
          />
        </ContentViewport>

        <StatusBar />
      </div>
    </div>
  );
}
