/**
 * Project renderer-facing contracts — Step 27.
 * No filesystem paths, no shell commands, no deletion.
 */

export type ProjectStatus = 'active' | 'archived';

export interface ProjectSnapshot {
  readonly project_id: string;
  readonly name: string;
  readonly description: string | null;
  readonly status: ProjectStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface ProjectListResponse {
  readonly projects: readonly ProjectSnapshot[];
  readonly count: number;
}

export interface ProjectCreateRequest {
  readonly name: string;
  readonly description?: string | null;
}

export interface ProjectUpdateRequest {
  readonly name?: string | null;
  readonly description?: string | null;
  readonly expected_revision: number;
}

export function isProjectSnapshot(v: unknown): v is ProjectSnapshot {
  if (typeof v !== 'object' || v === null) return false;
  const r = v as Record<string, unknown>;
  return typeof r['project_id'] === 'string' && typeof r['revision'] === 'number';
}

export function isProjectListResponse(v: unknown): v is ProjectListResponse {
  if (typeof v !== 'object' || v === null) return false;
  const r = v as Record<string, unknown>;
  return Array.isArray(r['projects']) && typeof r['count'] === 'number';
}
