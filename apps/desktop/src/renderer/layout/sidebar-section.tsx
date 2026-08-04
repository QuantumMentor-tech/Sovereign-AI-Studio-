import type { ReactElement } from 'react';
import type { NavigationGroup, NavigationItem, NavigationRouteId } from '../navigation/navigation-types.js';
import { SidebarItem } from './sidebar-item.js';

interface SidebarSectionProps {
  readonly group: NavigationGroup;
  readonly items: readonly NavigationItem[];
  readonly activeRouteId: NavigationRouteId;
  readonly isExpanded: boolean;
  readonly onNavigate: (id: NavigationRouteId) => void;
}

export function SidebarSection({
  group,
  items,
  activeRouteId,
  isExpanded,
  onNavigate,
}: SidebarSectionProps): ReactElement {
  return (
    <section aria-label={group.label}>
      {isExpanded && (
        <div
          aria-hidden="true"
          style={{
            padding: 'var(--space-3) var(--space-3) var(--space-1)',
            fontSize: '0.6875rem',
            fontWeight: 600,
            color: 'var(--color-text-muted)',
            textTransform: 'uppercase',
            letterSpacing: '0.07em',
          }}
        >
          {group.label}
        </div>
      )}
      <ul role="menu" aria-label={group.label} style={{ listStyle: 'none', margin: 0, padding: '0 var(--space-2)' }}>
        {items.map((item) => (
          <SidebarItem
            key={item.id}
            item={item}
            isActive={activeRouteId === item.id}
            isExpanded={isExpanded}
            onNavigate={onNavigate}
          />
        ))}
      </ul>
    </section>
  );
}
