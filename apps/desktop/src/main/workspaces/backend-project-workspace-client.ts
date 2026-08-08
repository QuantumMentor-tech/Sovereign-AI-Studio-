/**
 * Authenticated backend project/workspace HTTP client — Step 27.
 * Fixed paths only. No renderer-controlled URLs.
 */
import * as http from 'node:http';
import * as crypto from 'node:crypto';
import type {
  ProjectSnapshot, ProjectListResponse,
  ProjectCreateRequest, ProjectUpdateRequest,
} from '../../shared/project-contracts.js';
import type {
  WorkspaceSnapshot, WorkspaceListResponse,
  WorkspaceCreateRequest, WorkspaceUpdateRequest,
  WorkspaceSelectionSnapshot, WorkspaceSelectionRequest,
} from '../../shared/workspace-contracts.js';

const MAX_RESPONSE_BYTES = 256 * 1024;
const TIMEOUT_MS = 10_000;

async function httpRequest(
  port: number,
  token: string,
  method: string,
  path: string,
  body?: unknown,
): Promise<{ status: number; data: unknown }> {
  return new Promise((resolve, reject) => {
    const payload = body !== undefined ? JSON.stringify(body) : undefined;
    const headers: Record<string, string> = {
      'Authorization': `Bearer ${token}`,
      'Accept': 'application/json',
      'Host': `127.0.0.1:${port}`,
      'X-Request-ID': crypto.randomUUID(),
    };
    if (payload !== undefined) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = String(Buffer.byteLength(payload));
    }
    const req = http.request(
      { hostname: '127.0.0.1', port, path, method, headers },
      (res) => {
        let data = '';
        let total = 0;
        res.on('data', (chunk: Buffer) => {
          total += chunk.length;
          if (total > MAX_RESPONSE_BYTES) { req.destroy(); reject(new Error('backend_response_too_large')); return; }
          data += chunk.toString('utf8');
        });
        res.on('end', () => {
          try { resolve({ status: res.statusCode ?? 0, data: JSON.parse(data) }); }
          catch { reject(new Error('backend_response_invalid')); }
        });
        res.on('error', () => reject(new Error('backend_request_failed')));
      }
    );
    req.setTimeout(TIMEOUT_MS, () => { req.destroy(); reject(new Error('backend_request_timeout')); });
    req.on('error', () => reject(new Error('backend_request_failed')));
    if (payload !== undefined) req.write(payload);
    req.end();
  });
}

function buildQuery(params: Record<string, string | number | undefined>): string {
  const parts: string[] = [];
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined) parts.push(`${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`);
  }
  return parts.length > 0 ? '?' + parts.join('&') : '';
}

export class BackendProjectWorkspaceClient {
  constructor(private readonly _port: number, private readonly _token: string) {}

  // Projects
  async listProjects(opts: { status?: string; q?: string; limit?: number } = {}): Promise<ProjectListResponse> {
    const qs = buildQuery({ status: opts.status, q: opts.q, limit: opts.limit });
    const { status, data } = await httpRequest(this._port, this._token, 'GET', `/api/v1/projects${qs}`);
    if (status !== 200) throw new Error(`projects_list_failed_${status}`);
    return data as ProjectListResponse;
  }

  async createProject(req: ProjectCreateRequest): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'POST', '/api/v1/projects', req);
    if (status === 409) return { snapshot: (data as { error?: unknown }) as ProjectSnapshot, conflict: true };
    if (status !== 201) throw new Error(`project_create_failed_${status}`);
    return { snapshot: data as ProjectSnapshot, conflict: false };
  }

  async getProject(projectId: string): Promise<ProjectSnapshot | null> {
    const { status, data } = await httpRequest(this._port, this._token, 'GET', `/api/v1/projects/${encodeURIComponent(projectId)}`);
    if (status === 404) return null;
    if (status !== 200) throw new Error(`project_get_failed_${status}`);
    return data as ProjectSnapshot;
  }

  async updateProject(projectId: string, req: ProjectUpdateRequest): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'PATCH', `/api/v1/projects/${encodeURIComponent(projectId)}`, req);
    if (status === 409) return { snapshot: data as ProjectSnapshot, conflict: true };
    if (status !== 200) throw new Error(`project_update_failed_${status}`);
    return { snapshot: data as ProjectSnapshot, conflict: false };
  }

  async archiveProject(projectId: string, expected_revision: number): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'POST', `/api/v1/projects/${encodeURIComponent(projectId)}/archive`, { expected_revision });
    if (status === 409) return { snapshot: data as ProjectSnapshot, conflict: true };
    if (status !== 200) throw new Error(`project_archive_failed_${status}`);
    return { snapshot: data as ProjectSnapshot, conflict: false };
  }

  async restoreProject(projectId: string, expected_revision: number): Promise<{ snapshot: ProjectSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'POST', `/api/v1/projects/${encodeURIComponent(projectId)}/restore`, { expected_revision });
    if (status === 409) return { snapshot: data as ProjectSnapshot, conflict: true };
    if (status !== 200) throw new Error(`project_restore_failed_${status}`);
    return { snapshot: data as ProjectSnapshot, conflict: false };
  }

  // Workspaces
  async listWorkspaces(projectId: string, opts: { status?: string; q?: string; limit?: number } = {}): Promise<WorkspaceListResponse> {
    const qs = buildQuery({ status: opts.status, q: opts.q, limit: opts.limit });
    const { status, data } = await httpRequest(this._port, this._token, 'GET', `/api/v1/projects/${encodeURIComponent(projectId)}/workspaces${qs}`);
    if (status !== 200) throw new Error(`workspaces_list_failed_${status}`);
    return data as WorkspaceListResponse;
  }

  async createWorkspace(projectId: string, req: WorkspaceCreateRequest): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'POST', `/api/v1/projects/${encodeURIComponent(projectId)}/workspaces`, req);
    if (status === 409) return { snapshot: data as WorkspaceSnapshot, conflict: true };
    if (status !== 201) throw new Error(`workspace_create_failed_${status}`);
    return { snapshot: data as WorkspaceSnapshot, conflict: false };
  }

  async getWorkspace(workspaceId: string): Promise<WorkspaceSnapshot | null> {
    const { status, data } = await httpRequest(this._port, this._token, 'GET', `/api/v1/workspaces/${encodeURIComponent(workspaceId)}`);
    if (status === 404) return null;
    if (status !== 200) throw new Error(`workspace_get_failed_${status}`);
    return data as WorkspaceSnapshot;
  }

  async updateWorkspace(workspaceId: string, req: WorkspaceUpdateRequest): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'PATCH', `/api/v1/workspaces/${encodeURIComponent(workspaceId)}`, req);
    if (status === 409) return { snapshot: data as WorkspaceSnapshot, conflict: true };
    if (status !== 200) throw new Error(`workspace_update_failed_${status}`);
    return { snapshot: data as WorkspaceSnapshot, conflict: false };
  }

  async archiveWorkspace(workspaceId: string, expected_revision: number): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'POST', `/api/v1/workspaces/${encodeURIComponent(workspaceId)}/archive`, { expected_revision });
    if (status === 409) return { snapshot: data as WorkspaceSnapshot, conflict: true };
    if (status !== 200) throw new Error(`workspace_archive_failed_${status}`);
    return { snapshot: data as WorkspaceSnapshot, conflict: false };
  }

  async restoreWorkspace(workspaceId: string, expected_revision: number): Promise<{ snapshot: WorkspaceSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'POST', `/api/v1/workspaces/${encodeURIComponent(workspaceId)}/restore`, { expected_revision });
    if (status === 409) return { snapshot: data as WorkspaceSnapshot, conflict: true };
    if (status !== 200) throw new Error(`workspace_restore_failed_${status}`);
    return { snapshot: data as WorkspaceSnapshot, conflict: false };
  }

  // Selection
  async getSelection(): Promise<WorkspaceSelectionSnapshot> {
    const { status, data } = await httpRequest(this._port, this._token, 'GET', '/api/v1/workspaces/selection');
    if (status !== 200) throw new Error(`selection_get_failed_${status}`);
    return data as WorkspaceSelectionSnapshot;
  }

  async setSelection(req: WorkspaceSelectionRequest): Promise<{ snapshot: WorkspaceSelectionSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'PUT', '/api/v1/workspaces/selection', req);
    if (status === 409) return { snapshot: data as WorkspaceSelectionSnapshot, conflict: true };
    if (status !== 200) throw new Error(`selection_set_failed_${status}`);
    return { snapshot: data as WorkspaceSelectionSnapshot, conflict: false };
  }

  static fromBackendClient(client: import('../backend/backend-client.js').BackendClient): BackendProjectWorkspaceClient {
    return new BackendProjectWorkspaceClient(
      (client as unknown as { _port: number })._port,
      (client as unknown as { _token: string })._token,
    );
  }
}
