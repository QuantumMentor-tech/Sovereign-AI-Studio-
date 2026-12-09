/**
 * Project and workspace IPC payload validation — Step 27.
 */
import type { ProjectCreateRequest, ProjectUpdateRequest } from '../../shared/project-contracts.js';
import type { WorkspaceCreateRequest, WorkspaceUpdateRequest, WorkspaceSelectionRequest } from '../../shared/workspace-contracts.js';
import { WORKSPACE_TYPES } from '../../shared/workspace-contracts.js';

const CONTROL_RE = /[\x00-\x1f\x7f]/;

function validateName(v: unknown, field: string): string {
  if (typeof v !== 'string') throw new Error(`${field} must be a string`);
  const t = v.trim();
  if (!t) throw new Error(`${field} is required`);
  if (t.length > 120) throw new Error(`${field} must be at most 120 characters`);
  if (CONTROL_RE.test(t)) throw new Error(`${field} must not contain control characters`);
  if (t.includes('\n') || t.includes('\r')) throw new Error(`${field} must not contain newlines`);
  return t;
}

function validateDescription(v: unknown): string | null {
  if (v === null || v === undefined) return null;
  if (typeof v !== 'string') throw new Error('description must be a string or null');
  const t = v.trim();
  if (!t) return null;
  if (t.length > 2000) throw new Error('description must be at most 2000 characters');
  return t;
}

function validateRevision(v: unknown): number {
  if (typeof v !== 'number' || !Number.isInteger(v) || v < 1) {
    throw new Error('expected_revision must be a positive integer');
  }
  return v;
}

export function validateProjectCreate(raw: unknown): ProjectCreateRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  return {
    name: validateName(r['name'], 'name'),
    description: validateDescription(r['description']),
  };
}

export function validateProjectUpdate(raw: unknown): ProjectUpdateRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  return {
    ...('name' in r ? { name: r['name'] === null ? null : validateName(r['name'], 'name') } : {}),
    description: validateDescription(r['description']),
    expected_revision: validateRevision(r['expected_revision']),
  };
}

export function validateProjectArchiveRestore(raw: unknown): { expected_revision: number } {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  return { expected_revision: validateRevision(r['expected_revision']) };
}

export function validateWorkspaceCreate(raw: unknown): WorkspaceCreateRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  const wsType = r['workspace_type'] ?? 'general';
  if (!WORKSPACE_TYPES.includes(wsType as any)) throw new Error(`workspace_type must be one of ${WORKSPACE_TYPES.join(', ')}`);
  return {
    name: validateName(r['name'], 'name'),
    description: validateDescription(r['description']),
    workspace_type: wsType as import('../../shared/workspace-contracts.js').WorkspaceType,
  };
}

export function validateWorkspaceUpdate(raw: unknown): WorkspaceUpdateRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  return {
    ...('name' in r ? { name: r['name'] === null ? null : validateName(r['name'], 'name') } : {}),
    description: validateDescription(r['description']),
    expected_revision: validateRevision(r['expected_revision']),
  };
}

export function validateWorkspaceArchiveRestore(raw: unknown): { expected_revision: number } {
  return validateProjectArchiveRestore(raw);
}

export function validateWorkspaceListParams(raw: unknown): { projectId: string; status?: string; q?: string; limit?: number } {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  if (typeof r['projectId'] !== 'string' || !r['projectId']) throw new Error('projectId is required');
  return {
    projectId: r['projectId'] as string,
    ...(r['status'] !== undefined ? { status: r['status'] as string } : {}),
    ...(r['q'] !== undefined ? { q: r['q'] as string } : {}),
    ...(r['limit'] !== undefined ? { limit: r['limit'] as number } : {}),
  };
}

export function validateSelectionRequest(raw: unknown): WorkspaceSelectionRequest {
  if (typeof raw !== 'object' || raw === null) throw new Error('Request must be an object');
  const r = raw as Record<string, unknown>;
  return {
    active_project_id: r['active_project_id'] as string | null ?? null,
    active_workspace_id: r['active_workspace_id'] as string | null ?? null,
    expected_revision: validateRevision(r['expected_revision']),
  };
}
