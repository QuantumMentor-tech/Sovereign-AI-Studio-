import type { ReactElement } from 'react';
import type { NavigationRouteId } from '../navigation/navigation-types.js';
import { NAVIGATION_GROUPS, getItemsByGroup } from '../navigation/navigation-registry.js';
import { SidebarSection } from './sidebar-section.js';
import { ProductMark } from '../branding/product-mark.js';
import { CollapseIcon, ExpandIcon, SettingsIcon } from '../icons/navigation-icons.js';

interface SidebarProps {
  readonly activeRouteId: NavigationRouteId;
  readonly isExpanded: boolean;
  readonly onNavigate: (id: NavigationRouteId) => void;
  readonly onToggle: () => void;
}

const EXPANDED_WIDTH = '248px';
const COLLAPSED_WIDTH = '72px';

export function Sidebar({
  activeRouteId,
  isExpanded,
  onNavigate,
  onToggle,
}: SidebarProps): ReactElement {
  // Separate settings from the rest so it renders at the bottom
  const mainGroups = NAVIGATION_GROUPS.filter((g) => g.id !== 'system');
  const systemGroup = NAVIGATION_GROUPS.find((g) => g.id === 'system');

  return (
    <nav
      aria-label="Primary navigation"
      style={{
        width: isExpanded ? EXPANDED_WIDTH : COLLAPSED_WIDTH,
        minWidth: isExpanded ? EXPANDED_WIDTH : COLLAPSED_WIDTH,
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        background: 'var(--color-sidebar-bg)',
        borderRight: '1px solid var(--color-border)',
        overflow: 'hidden',
        transition: 'width var(--motion-normal), min-width var(--motion-normal)',
        flexShrink: 0,
      }}
    >
      {/* Branding */}
      <div
        style={{
          padding: 'var(--space-4) var(--space-4) var(--space-3)',
          borderBottom: '1px solid var(--color-border-subtle)',
          flexShrink: 0,
          overflow: 'hidden',
        }}
      >
        <ProductMark expanded={isExpanded} />
      </div>

      {/* Navigation sections — scrollable */}
      <div
        style={{
          flex: 1,
          overflowY: 'auto',
          overflowX: 'hidden',
          padding: 'var(--space-2) 0',
        }}
      >
        {mainGroups
          .sort((a, b) => a.order - b.order)
          .map((group) => (
            <SidebarSection
              key={group.id}
              group={group}
              items={getItemsByGroup(group.id)}
              activeRouteId={activeRouteId}
              isExpanded={isExpanded}
              onNavigate={onNavigate}
            />
          ))}
      </div>

      {/* Bottom: system group + collapse control */}
      <div
        style={{
          flexShrink: 0,
          borderTop: '1px solid var(--color-border-subtle)',
          padding: 'var(--space-2) 0',
        }}
      >
        {systemGroup !== undefined && (
          <SidebarSection
            group={systemGroup}
            items={getItemsByGroup('system')}
            activeRouteId={activeRouteId}
            isExpanded={isExpanded}
            onNavigate={onNavigate}
          />
        )}

        {/* Collapse/expand control */}
        <div style={{ padding: '0 var(--space-2)', marginTop: 'var(--space-1)' }}>
          <button
            aria-label={isExpanded ? 'Collapse sidebar' : 'Expand sidebar'}
            onClick={onToggle}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: isExpanded ? 'flex-start' : 'center',
              gap: isExpanded ? 'var(--space-3)' : '0',
              width: '100%',
              padding: 'var(--space-2) var(--space-3)',
              background: 'transparent',
              border: 'none',
              borderRadius: 'var(--radius-sm)',
              color: 'var(--color-text-muted)',
              cursor: 'pointer',
              fontSize: '0.875rem',
            }}
          >
            {isExpanded ? <CollapseIcon /> : <ExpandIcon />}
            {isExpanded && <span>Collapse</span>}
          </button>
        </div>
      </div>
    </nav>
  );
}
