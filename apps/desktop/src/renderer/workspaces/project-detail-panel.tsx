/**
 * Project detail panel — Step 27.
 */
import type { ReactElement } from 'react';
import { Card, Stack } from '@sovereign/design-system';
import type { ProjectSnapshot } from '../../shared/project-contracts.js';
import { ArchiveControl } from './archive-control.js';

interface ProjectDetailPanelProps {
  readonly project: ProjectSnapshot;
  readonly onArchived?: () => void;
}

export function ProjectDetailPanel({ project, onArchived }: ProjectDetailPanelProps): ReactElement {
  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
          {project.name}
          {project.status === 'archived' && (
            <span style={{ marginLeft: 'var(--sov-space-3)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', fontWeight: 'normal' }}>(Archived)</span>
          )}
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          {project.description && (
            <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>{project.description}</p>
          )}
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            <span>Created {new Date(project.created_at).toLocaleDateString()}</span>
          </div>
          <ArchiveControl
            type="project"
            name={project.name}
            status={project.status as 'active' | 'archived'}
            revision={project.revision}
            id={project.project_id}
            {...(onArchived !== undefined ? { onDone: onArchived } : {})}
          />
        </Stack>
      </Card.Body>
    </Card>
  );
}
