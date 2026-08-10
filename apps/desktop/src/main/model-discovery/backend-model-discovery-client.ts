/**
 * Backend model discovery client — Step 32.
 * Main-process only. node:http. Fixed paths. Bearer auth. Size-limited.
 * Resolves source tokens before making requests. No renderer paths accepted.
 */
import * as http from 'node:http';

const MAX_RESPONSE_BYTES = 2 * 1024 * 1024; // 2 MiB

export interface ModelDiscoveryClientConfig {
  port: number;
  token: string;
}

function _request<T>(
  config: ModelDiscoveryClientConfig,
  method: 'GET' | 'POST',
  pathname: string,
  body?: object,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const payload = body ? JSON.stringify(body) : undefined;
    const headers: Record<string, string | number> = {
      Authorization: `Bearer ${config.token}`,
      Host: '127.0.0.1',
    };
    if (payload) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = Buffer.byteLength(payload);
    }
    const options: http.RequestOptions = {
      hostname: '127.0.0.1',
      port: config.port,
      path: pathname,
      method,
      headers,
    };
    const req = http.request(options, (res) => {
      let data = '';
      let bytes = 0;
      res.on('data', (chunk: Buffer) => {
        bytes += chunk.length;
        if (bytes > MAX_RESPONSE_BYTES) {
          req.destroy();
          reject(new Error('discovery_response_too_large'));
          return;
        }
        data += chunk.toString();
      });
      res.on('end', () => {
        try {
          if (res.statusCode && res.statusCode >= 400) {
            reject(new Error(`discovery_backend_error_${res.statusCode}`));
          } else {
            resolve(JSON.parse(data) as T);
          }
        } catch {
          reject(new Error('discovery_response_parse_error'));
        }
      });
    });
    req.on('error', () => reject(new Error('discovery_request_failed')));
    const timer = setTimeout(() => {
      req.destroy();
      reject(new Error('discovery_request_timeout'));
    }, 30_000);
    req.on('close', () => clearTimeout(timer));
    if (payload) req.write(payload);
    req.end();
  });
}

export class BackendModelDiscoveryClient {
  constructor(private readonly _config: ModelDiscoveryClientConfig) {}

  startDiscovery(projectId: string, workspaceId: string | null, sourcePath: string, sourceKind: string) {
    return _request(this._config, 'POST', '/api/v1/models/discovery/start', {
      project_id: projectId,
      workspace_id: workspaceId,
      source_path: sourcePath,
      source_kind: sourceKind,
    });
  }

  listRuns(projectId: string) {
    return _request(this._config, 'GET', `/api/v1/models/discovery/runs?project_id=${encodeURIComponent(projectId)}`);
  }

  getRun(runId: string) {
    return _request(this._config, 'GET', `/api/v1/models/discovery/runs/${encodeURIComponent(runId)}`);
  }

  listCandidates(runId: string) {
    return _request(this._config, 'GET', `/api/v1/models/discovery/runs/${encodeURIComponent(runId)}/candidates`);
  }

  registerCandidate(candidateId: string, projectId: string, workspaceId: string | null, displayName: string | null) {
    return _request(this._config, 'POST', `/api/v1/models/discovery/candidates/${encodeURIComponent(candidateId)}/register`, {
      project_id: projectId,
      workspace_id: workspaceId,
      display_name: displayName,
    });
  }

  ignoreCandidate(candidateId: string) {
    return _request(this._config, 'POST', `/api/v1/models/discovery/candidates/${encodeURIComponent(candidateId)}/ignore`);
  }

  refreshSource(modelId: string) {
    return _request(this._config, 'POST', `/api/v1/models/${encodeURIComponent(modelId)}/source/refresh`);
  }

  getMetadata(modelId: string) {
    return _request(this._config, 'GET', `/api/v1/models/${encodeURIComponent(modelId)}/discovery-metadata`);
  }
}
