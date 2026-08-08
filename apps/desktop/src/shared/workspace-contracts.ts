/**
 * Workspace renderer-facing contracts — Step 27.
 * No filesystem paths, no shell commands, no deletion.
 */

export type WorkspaceStatus = 'active' | 'archived';
export type WorkspaceType = 'general' | 'development' | 'research' | 'documentation' | 'testing';

export const WORKSPACE_TYPES: readonly WorkspaceType[] = [
  'general', 'development', 'research', 'documentation', 'testing',
];

export interface WorkspaceSnapshot {
  readonly workspace_id: string;
  readonly project_id: string;
  readonly name: string;
  readonly description: string | null;
  readonly workspace_type: WorkspaceType;
  readonly status: WorkspaceStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface WorkspaceListResponse {
  readonly workspaces: readonly WorkspaceSnapshot[];
  readonly count: number;
}

export interface WorkspaceCreateRequest {
  readonly name: string;
  readonly description?: string | null;
  readonly workspace_type?: WorkspaceType;
}

export interface WorkspaceUpdateRequest {
  readonly name?: string | null;
  readonly description?: string | null;
  readonly expected_revision: number;
}

export interface WorkspaceSelectionSnapshot {
  readonly active_project_id: string | null;
  readonly active_workspace_id: string | null;
  readonly revision: number;
  readonly updated_at: string;
}

export interface WorkspaceSelectionRequest {
  readonly active_project_id: string | null;
  readonly active_workspace_id: string | null;
  readonly expected_revision: number;
}

export function isWorkspaceSnapshot(v: unknown): v is WorkspaceSnapshot {
  if (typeof v !== 'object' || v === null) return false;
  const r = v as Record<string, unknown>;
  return typeof r['workspace_id'] === 'string' && typeof r['revision'] === 'number';
}

export function isWorkspaceSelectionSnapshot(v: unknown): v is WorkspaceSelectionSnapshot {
  if (typeof v !== 'object' || v === null) return false;
  const r = v as Record<string, unknown>;
  return typeof r['revision'] === 'number' && 'active_project_id' in r;
}
