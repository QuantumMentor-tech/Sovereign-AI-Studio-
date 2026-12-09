/**
 * Workspace detail panel — Step 27.
 */
import type { ReactElement } from 'react';
import { Card, Stack, Button } from '@sovereign/design-system';
import type { WorkspaceSnapshot } from '../../shared/workspace-contracts.js';
import { ArchiveControl } from './archive-control.js';

interface WorkspaceDetailPanelProps {
  readonly workspace: WorkspaceSnapshot;
  readonly isSelected?: boolean;
  readonly onSelect?: () => void;
  readonly onArchived?: () => void;
}

export function WorkspaceDetailPanel({ workspace, isSelected, onSelect, onArchived }: WorkspaceDetailPanelProps): ReactElement {
  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
            {workspace.name}
            {workspace.status === 'archived' && (
              <span style={{ marginLeft: 'var(--sov-space-3)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', fontWeight: 'normal' }}>(Archived)</span>
            )}
          </h3>
          {workspace.status === 'active' && onSelect && (
            <Button
              variant={isSelected ? 'primary' : 'ghost'}
              size="sm"
              onClick={onSelect}
              aria-pressed={isSelected}
              aria-label={isSelected ? `${workspace.name} is the active workspace` : `Select ${workspace.name}`}
            >
              {isSelected ? 'Active' : 'Select'}
            </Button>
          )}
        </div>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
            Type: {workspace.workspace_type}
          </div>
          {workspace.description && (
            <p style={{ margin: 0, fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>{workspace.description}</p>
          )}
          <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            No directories or repositories are associated with this workspace.
          </p>
          <ArchiveControl
            type="workspace"
            name={workspace.name}
            status={workspace.status as 'active' | 'archived'}
            revision={workspace.revision}
            id={workspace.workspace_id}
            {...(onArchived !== undefined ? { onDone: onArchived } : {})}
          />
        </Stack>
      </Card.Body>
    </Card>
  );
}
