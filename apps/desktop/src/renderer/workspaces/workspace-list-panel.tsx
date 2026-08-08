/**
 * Workspace list panel — Step 27.
 */
import type { ReactElement } from 'react';
import { Card } from '@sovereign/design-system';
import type { WorkspaceSnapshot } from '../../shared/workspace-contracts.js';

interface WorkspaceListPanelProps {
  readonly workspaces: readonly WorkspaceSnapshot[];
  readonly selectedId: string | null;
  readonly onSelect: (id: string) => void;
}

export function WorkspaceListPanel({ workspaces, selectedId, onSelect }: WorkspaceListPanelProps): ReactElement {
  if (workspaces.length === 0) {
    return (
      <Card variant="outlined" padding="md">
        <Card.Body>
          <p style={{ margin: 0, color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-200)' }}>
            No workspaces in this project. Create one to continue.
          </p>
        </Card.Body>
      </Card>
    );
  }
  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Workspaces ({workspaces.length})
        </h3>
      </Card.Header>
      <Card.Body>
        <ul role="listbox" aria-label="Workspaces" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {workspaces.map(w => (
            <li key={w.workspace_id} role="option" aria-selected={selectedId === w.workspace_id}>
              <button
                onClick={() => onSelect(w.workspace_id)}
                aria-pressed={selectedId === w.workspace_id}
                style={{
                  display: 'flex', justifyContent: 'space-between', width: '100%', textAlign: 'left',
                  padding: 'var(--sov-space-2) var(--sov-space-3)',
                  background: selectedId === w.workspace_id ? 'var(--sov-color-surface-raised)' : 'transparent',
                  border: '1px solid transparent',
                  borderColor: selectedId === w.workspace_id ? 'var(--sov-color-border-default)' : 'transparent',
                  borderRadius: 'var(--sov-radius-sm)',
                  cursor: 'pointer',
                  color: 'var(--sov-color-text-primary)',
                  fontSize: 'var(--sov-font-size-200)',
                }}
              >
                <span>{w.name}</span>
                <span style={{ color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-100)' }}>{w.workspace_type}</span>
              </button>
            </li>
          ))}
        </ul>
      </Card.Body>
    </Card>
  );
}
