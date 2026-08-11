/**
 * Backend runtime client — Step 33.
 * Main-process only. node:http. Fixed paths. Bearer auth. Size-limited.
 * No executable paths, flags, or environment from renderer.
 */
import * as http from 'node:http';
import type {
  AdapterInfo, AdapterProbeResult, ModelCompatibilityResult,
  GenerateOnceRequest, GenerateOnceResult, RuntimeStatus,
} from '../../shared/runtime-contracts.js';

const MAX_RESPONSE_BYTES = 1 * 1024 * 1024; // 1 MiB

export interface RuntimeClientConfig {
  port: number;
  token: string;
}

function _request<T>(
  config: RuntimeClientConfig,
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
          reject(new Error('runtime_response_too_large'));
          return;
        }
        data += chunk.toString();
      });
      res.on('end', () => {
        try {
          if (res.statusCode && res.statusCode >= 400) {
            reject(new Error(`runtime_backend_error_${res.statusCode}`));
          } else {
            resolve(JSON.parse(data) as T);
          }
        } catch {
          reject(new Error('runtime_response_parse_error'));
        }
      });
    });
    req.on('error', () => reject(new Error('runtime_request_failed')));
    const timer = setTimeout(() => {
      req.destroy();
      reject(new Error('runtime_request_timeout'));
    }, 130_000); // Slightly more than server timeout
    req.on('close', () => clearTimeout(timer));
    if (payload) req.write(payload);
    req.end();
  });
}

export class BackendRuntimeClient {
  constructor(private readonly _config: RuntimeClientConfig) {}

  listAdapters(): Promise<AdapterInfo[]> {
    return _request<AdapterInfo[]>(this._config, 'GET', '/api/v1/runtime/adapters');
  }

  probeAdapters(): Promise<AdapterProbeResult[]> {
    return _request<AdapterProbeResult[]>(this._config, 'POST', '/api/v1/runtime/adapters/probe');
  }

  getCompatibility(modelId: string, adapterId?: string): Promise<ModelCompatibilityResult[]> {
    const qs = adapterId ? `?adapter_id=${encodeURIComponent(adapterId)}` : '';
    return _request<ModelCompatibilityResult[]>(
      this._config, 'GET',
      `/api/v1/runtime/models/${encodeURIComponent(modelId)}/compatibility${qs}`,
    );
  }

  prepareModel(modelId: string, adapterId: string): Promise<unknown> {
    return _request<unknown>(
      this._config, 'POST',
      `/api/v1/runtime/models/${encodeURIComponent(modelId)}/prepare`,
      { adapter_id: adapterId },
    );
  }

  generateOnce(request: GenerateOnceRequest): Promise<GenerateOnceResult> {
    return _request<GenerateOnceResult>(
      this._config, 'POST',
      `/api/v1/runtime/models/${encodeURIComponent(request.model_id)}/generate-once`,
      request,
    );
  }

  stopRuntime(): Promise<unknown> {
    return _request<unknown>(this._config, 'POST', '/api/v1/runtime/stop');
  }

  getStatus(): Promise<RuntimeStatus> {
    return _request<RuntimeStatus>(this._config, 'GET', '/api/v1/runtime/status');
  }
}
