/**
 * Backend hardware client — Step 31.
 * Main-process only. node:http. Fixed paths. Bearer auth. Size-limited.
 * No probe options accepted from renderer.
 */
import * as http from 'node:http';
import type { HardwareRefreshResult } from '../../shared/hardware-contracts.js';

const MAX_RESPONSE_BYTES = 512 * 1024; // 512 KiB

export interface HardwareClientConfig {
  port: number;
  token: string;
}

function _request<T>(
  config: HardwareClientConfig,
  method: 'GET' | 'POST',
  pathname: string,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const options: http.RequestOptions = {
      hostname: '127.0.0.1',
      port: config.port,
      path: pathname,
      method,
      headers: {
        Authorization: `Bearer ${config.token}`,
        Host: '127.0.0.1',
      },
    };
    const req = http.request(options, (res) => {
      let data = '';
      let bytes = 0;
      res.on('data', (chunk: Buffer) => {
        bytes += chunk.length;
        if (bytes > MAX_RESPONSE_BYTES) {
          req.destroy();
          reject(new Error('hardware_response_too_large'));
          return;
        }
        data += chunk.toString();
      });
      res.on('end', () => {
        try {
          if (res.statusCode && res.statusCode >= 400) {
            reject(new Error(`hardware_backend_error_${res.statusCode}`));
          } else {
            resolve(JSON.parse(data) as T);
          }
        } catch {
          reject(new Error('hardware_response_parse_error'));
        }
      });
    });
    req.on('error', () => reject(new Error('hardware_request_failed')));
    const timer = setTimeout(() => {
      req.destroy();
      reject(new Error('hardware_request_timeout'));
    }, 10_000);
    req.on('close', () => clearTimeout(timer));
    req.end();
  });
}

export class BackendHardwareClient {
  constructor(private readonly _config: HardwareClientConfig) {}

  getCapabilities(): Promise<HardwareRefreshResult> {
    return _request<HardwareRefreshResult>(this._config, 'GET', '/api/v1/hardware/capabilities');
  }

  refreshCapabilities(): Promise<HardwareRefreshResult> {
    return _request<HardwareRefreshResult>(this._config, 'POST', '/api/v1/hardware/refresh');
  }
}
