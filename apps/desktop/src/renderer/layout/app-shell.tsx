import type { ReactElement } from 'react';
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

interface AppShellProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

export function AppShell({ runtimeInfo }: AppShellProps): ReactElement {
  const { state, navigateTo, toggleSidebar, resetToHome } = useNavigation();
  const activeItem = ROUTE_MAP.get(state.activeRouteId);

  // Update document title on route change
  if (typeof document !== 'undefined') {
    document.title = `${activeItem?.pageHeading ?? 'Page'} | Sovereign AI Studio`;
  }

  return (
    <div
      style={{
        display: 'flex',
        height: '100vh',
        overflow: 'hidden',
        background: 'var(--color-bg)',
        position: 'relative',
      }}
    >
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
