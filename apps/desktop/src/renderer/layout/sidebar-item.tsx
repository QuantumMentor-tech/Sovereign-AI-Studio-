import type { ReactElement } from 'react';
import type { NavigationItem, NavigationRouteId } from '../navigation/navigation-types.js';
import {
  HomeIcon, WorkspacesIcon, AgentsIcon, ModelsIcon,
  KnowledgeIcon, ToolsIcon, ModelLabIcon, ActivityIcon, SettingsIcon,
} from '../icons/navigation-icons.js';

interface SidebarItemProps {
  readonly item: NavigationItem;
  readonly isActive: boolean;
  readonly isExpanded: boolean;
  readonly onNavigate: (id: NavigationRouteId) => void;
}

function IconForRoute({ id }: { id: NavigationRouteId }): ReactElement {
  switch (id) {
    case 'home':       return <HomeIcon />;
    case 'workspaces': return <WorkspacesIcon />;
    case 'agents':     return <AgentsIcon />;
    case 'models':     return <ModelsIcon />;
    case 'knowledge':  return <KnowledgeIcon />;
    case 'tools':      return <ToolsIcon />;
    case 'model-lab':  return <ModelLabIcon />;
    case 'activity':   return <ActivityIcon />;
    case 'settings':   return <SettingsIcon />;
    default: {
      const _: never = id;
      return <span aria-hidden="true">{String(_)}</span>;
    }
  }
}

export function SidebarItem({
  item,
  isActive,
  isExpanded,
  onNavigate,
}: SidebarItemProps): ReactElement {
  const handleClick = (): void => { onNavigate(item.id); };
  const handleKeyDown = (e: React.KeyboardEvent): void => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      onNavigate(item.id);
    }
  };

  return (
    <li role="none">
      <button
        role="menuitem"
        aria-current={isActive ? 'page' : undefined}
        aria-label={isExpanded ? undefined : item.shortLabel}
        title={isExpanded ? undefined : item.shortLabel}
        data-sov-nav-item={item.id}
        onClick={handleClick}
        onKeyDown={handleKeyDown}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: isExpanded ? 'var(--space-3)' : '0',
          width: '100%',
          padding: isExpanded ? 'var(--space-2) var(--space-3)' : 'var(--space-2)',
          justifyContent: isExpanded ? 'flex-start' : 'center',
          background: isActive ? 'var(--color-nav-active-bg)' : 'transparent',
          color: isActive ? 'var(--color-nav-active-text)' : 'var(--color-nav-text)',
          border: 'none',
          borderRadius: 'var(--radius-sm)',
          cursor: 'pointer',
          fontSize: '0.875rem',
          fontWeight: isActive ? 600 : 400,
          textAlign: 'left',
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
          transition: 'background var(--motion-fast), color var(--motion-fast)',
          position: 'relative',
        }}
      >
        {/* Active indicator */}
        {isActive && (
          <span
            aria-hidden="true"
            style={{
              position: 'absolute',
              left: 0,
              top: '50%',
              transform: 'translateY(-50%)',
              width: '3px',
              height: '60%',
              background: 'var(--color-accent)',
              borderRadius: '0 2px 2px 0',
            }}
          />
        )}

        <span aria-hidden="true" style={{ flexShrink: 0, display: 'flex', alignItems: 'center' }}>
          <IconForRoute id={item.id} />
        </span>

        {isExpanded && (
          <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {item.label}
          </span>
        )}

        {isExpanded && item.availability === 'placeholder' && (
          <span
            aria-hidden="true"
            style={{
              marginLeft: 'auto',
              fontSize: '0.625rem',
              color: 'var(--color-text-muted)',
              background: 'var(--color-surface-elevated)',
              padding: '1px 5px',
              borderRadius: '999px',
              flexShrink: 0,
            }}
          >
            soon
          </span>
        )}
      </button>
    </li>
  );
}
