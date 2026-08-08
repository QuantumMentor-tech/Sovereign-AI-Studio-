/**
 * Active workspace selection display — Step 27.
 */
import type { ReactElement } from 'react';
import type { ProjectSnapshot } from '../../shared/project-contracts.js';
import type { WorkspaceSnapshot } from '../../shared/workspace-contracts.js';

interface WorkspaceSelectionProps {
  readonly project: ProjectSnapshot | null;
  readonly workspace: WorkspaceSnapshot | null;
  readonly onSelect?: (projectId: string, workspaceId: string, revision: number) => void;
}

export function WorkspaceSelection({ project, workspace }: WorkspaceSelectionProps): ReactElement {
  if (project && workspace) {
    return (
      <div
        aria-label={`Active workspace: ${project.name} / ${workspace.name}`}
        style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}
      >
        <span style={{ color: 'var(--sov-color-text-tertiary)' }}>{project.name}</span>
        <span style={{ color: 'var(--sov-color-text-tertiary)', margin: '0 var(--sov-space-1)' }}>/</span>
        <span style={{ color: 'var(--sov-color-text-primary)', fontWeight: 'var(--sov-font-weight-medium)' }}>{workspace.name}</span>
      </div>
    );
  }
  return (
    <span
      aria-label="No workspace selected"
      style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', fontStyle: 'italic' }}
    >
      No workspace selected
    </span>
  );
}
