/**
 * Project list panel — Step 27.
 */
import type { ReactElement } from 'react';
import { Card } from '@sovereign/design-system';
import type { ProjectSnapshot } from '../../shared/project-contracts.js';

interface ProjectListPanelProps {
  readonly projects: readonly ProjectSnapshot[];
  readonly selectedId: string | null;
  readonly onSelect: (id: string) => void;
}

export function ProjectListPanel({ projects, selectedId, onSelect }: ProjectListPanelProps): ReactElement {
  if (projects.length === 0) {
    return (
      <Card variant="outlined" padding="md">
        <Card.Body>
          <p style={{ margin: 0, color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-200)' }}>
            No projects yet. Create your first project to get started.
          </p>
        </Card.Body>
      </Card>
    );
  }
  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Projects ({projects.length})
        </h3>
      </Card.Header>
      <Card.Body>
        <ul role="listbox" aria-label="Projects" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {projects.map(p => (
            <li key={p.project_id} role="option" aria-selected={selectedId === p.project_id}>
              <button
                onClick={() => onSelect(p.project_id)}
                aria-pressed={selectedId === p.project_id}
                style={{
                  display: 'block', width: '100%', textAlign: 'left',
                  padding: 'var(--sov-space-2) var(--sov-space-3)',
                  background: selectedId === p.project_id ? 'var(--sov-color-surface-raised)' : 'transparent',
                  border: '1px solid transparent',
                  borderColor: selectedId === p.project_id ? 'var(--sov-color-border-default)' : 'transparent',
                  borderRadius: 'var(--sov-radius-sm)',
                  cursor: 'pointer',
                  color: 'var(--sov-color-text-primary)',
                  fontSize: 'var(--sov-font-size-200)',
                }}
              >
                <span>{p.name}</span>
                {p.status === 'archived' && <span style={{ marginLeft: 'var(--sov-space-2)', color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-100)' }}>Archived</span>}
              </button>
            </li>
          ))}
        </ul>
      </Card.Body>
    </Card>
  );
}
