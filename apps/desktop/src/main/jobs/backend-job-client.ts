/**
 * Electron-main job client — Step 23 (updated from Step 22).
 * Added: cancelJob method.
 */
import * as http from 'node:http';
import * as crypto from 'node:crypto';
import type { BackendClient } from '../backend/backend-client.js';
import { BackendJobEventStream } from './backend-job-event-stream.js';
import type {
  TaskCatalogResponse,
  JobSnapshot,
  JobSubmitRequest,
  JobListQuery,
  JobListResponse,
} from '../../shared/task-contracts.js';

const MAX_RESPONSE_BYTES = 256 * 1024;
const TIMEOUT_MS = 10_000;

const PATHS = {
  CATALOG:  '/api/v1/tasks/catalog',
  JOBS:     '/api/v1/jobs',
  JOB:      (id: string) => `/api/v1/jobs/${id}`,
  JOB_CANCEL: (id: string) => `/api/v1/jobs/${id}/cancel`,
} as const;

/** Internal HTTP helper reusing the client's connection parameters. */
async function doRequest(
  port: number,
  token: string,
  method: string,
  path: string,
  body?: unknown,
): Promise<unknown> {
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
          try { resolve({ status: res.statusCode, body: JSON.parse(data) }); }
          catch { reject(new Error('backend_readiness_failed')); }
        });
        res.on('error', () => reject(new Error('backend_request_timeout')));
      }
    );
    req.setTimeout(TIMEOUT_MS, () => { req.destroy(); reject(new Error('backend_request_timeout')); });
    req.on('error', () => reject(new Error('backend_request_timeout')));
    if (payload !== undefined) req.write(payload);
    req.end();
  });
}

export class BackendJobClient {
  constructor(
    private readonly _port: number,
    private readonly _token: string,
  ) {}

  async getTaskCatalog(): Promise<TaskCatalogResponse> {
    const res = await doRequest(this._port, this._token, 'GET', PATHS.CATALOG) as { status: number; body: unknown };
    if (res.status !== 200) throw new Error('backend_readiness_failed');
    return res.body as TaskCatalogResponse;
  }

  async submitJob(request: JobSubmitRequest & { client_request_id: string }): Promise<JobSnapshot> {
    const res = await doRequest(this._port, this._token, 'POST', PATHS.JOBS, request) as { status: number; body: unknown };
    if (res.status === 202) return res.body as JobSnapshot;
    const err = (res.body as Record<string, unknown>)?.['error'] as Record<string, string> | undefined;
    throw new Error(err?.['code'] ?? 'internal_job_error');
  }

  async getJob(jobId: string): Promise<JobSnapshot | null> {
    const res = await doRequest(this._port, this._token, 'GET', PATHS.JOB(jobId)) as { status: number; body: unknown };
    if (res.status === 404) return null;
    if (res.status === 200) return res.body as JobSnapshot;
    throw new Error('backend_readiness_failed');
  }

  async listJobs(query: JobListQuery = {}): Promise<JobListResponse> {
    const params = new URLSearchParams();
    if (query.limit !== undefined) params.set('limit', String(query.limit));
    if (query.state) params.set('state', query.state);
    const path = `${PATHS.JOBS}?${params.toString()}`;
    const res = await doRequest(this._port, this._token, 'GET', path) as { status: number; body: unknown };
    if (res.status !== 200) throw new Error('backend_readiness_failed');
    return res.body as JobListResponse;
  }

  async cancelJob(jobId: string): Promise<JobSnapshot> {
    const res = await doRequest(this._port, this._token, 'POST', PATHS.JOB_CANCEL(jobId)) as { status: number; body: unknown };
    if (res.status === 200) return res.body as JobSnapshot;
    const err = (res.body as Record<string, unknown>)?.['error'] as Record<string, string> | undefined;
    throw new Error(err?.['code'] ?? 'internal_job_error');
  }

  /** Create a job event stream using this client's connection parameters. */
  createEventStream(generation: number): BackendJobEventStream {
    return new BackendJobEventStream(this._port, this._token, generation);
  }

  /** Create from a BackendClient's internal connection (main-only). */
  static fromBackendClient(client: BackendClient): BackendJobClient {
    // Access internal properties — these are main-process-only
    return new BackendJobClient(
      (client as unknown as { _port: number })._port,
      (client as unknown as { _token: string })._token,
    );
  }
}
