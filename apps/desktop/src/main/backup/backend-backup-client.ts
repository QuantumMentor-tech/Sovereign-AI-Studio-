/**
 * Backend backup client — Step 30.
 * Main-process-only HTTP client for backup/recovery API calls.
 * Uses node:http. Fixed host 127.0.0.1. Bearer auth. Size-limited response.
 * Never exposes paths in logs or error messages.
 */
import * as http from 'node:http';

const MAX_RESPONSE_BYTES = 1 * 1024 * 1024; // 1 MiB

export interface BackupClientConfig {
  port: number;
  token: string;
}

function _post<T>(
  config: BackupClientConfig,
  pathname: string,
  body: object,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const payload = JSON.stringify(body);
    const options: http.RequestOptions = {
      hostname: '127.0.0.1',
      port: config.port,
      path: pathname,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(payload),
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
          reject(new Error('backup_response_too_large'));
          return;
        }
        data += chunk.toString();
      });
      res.on('end', () => {
        try {
          const parsed = JSON.parse(data) as T;
          if (res.statusCode && res.statusCode >= 400) {
            reject(new Error(`backup_backend_error_${res.statusCode}`));
          } else {
            resolve(parsed);
          }
        } catch {
          reject(new Error('backup_response_parse_error'));
        }
      });
    });
    req.on('error', () => reject(new Error('backup_request_failed')));
    const timer = setTimeout(() => {
      req.destroy();
      reject(new Error('backup_request_timeout'));
    }, 60_000);
    req.on('close', () => clearTimeout(timer));
    req.write(payload);
    req.end();
  });
}

function _get<T>(
  config: BackupClientConfig,
  pathname: string,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const options: http.RequestOptions = {
      hostname: '127.0.0.1',
      port: config.port,
      path: pathname,
      method: 'GET',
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
          reject(new Error('backup_response_too_large'));
          return;
        }
        data += chunk.toString();
      });
      res.on('end', () => {
        try {
          resolve(JSON.parse(data) as T);
        } catch {
          reject(new Error('backup_response_parse_error'));
        }
      });
    });
    req.on('error', () => reject(new Error('backup_request_failed')));
    const timer = setTimeout(() => {
      req.destroy();
      reject(new Error('backup_request_timeout'));
    }, 60_000);
    req.on('close', () => clearTimeout(timer));
    req.end();
  });
}

export class BackendBackupClient {
  constructor(private readonly _config: BackupClientConfig) {}

  createBackup(outputPath: string, overwriteConfirmed: boolean) {
    return _post(this._config, '/api/v1/backups/create', {
      output_path: outputPath,
      overwrite_confirmed: overwriteConfirmed,
    });
  }

  validateBackup(sourcePath: string) {
    return _post(this._config, '/api/v1/backups/validate', { source_path: sourcePath });
  }

  createExport(outputPath: string) {
    return _post(this._config, '/api/v1/exports/create', { output_path: outputPath });
  }

  planImport(sourcePath: string) {
    return _post(this._config, '/api/v1/imports/plan', { source_path: sourcePath });
  }

  applyImport(sourcePath: string, conflictResolutions: object[] = []) {
    return _post(this._config, '/api/v1/imports/apply', {
      source_path: sourcePath,
      conflict_resolutions: conflictResolutions,
    });
  }

  validateRestore(sourcePath: string) {
    return _post(this._config, '/api/v1/recovery/restore/validate', { source_path: sourcePath });
  }

  applyRestore(sourcePath: string, confirmed: boolean) {
    return _post(this._config, '/api/v1/recovery/restore/apply', {
      source_path: sourcePath,
      confirmed,
    });
  }

  getHistory() {
    return _get(this._config, '/api/v1/recovery/history');
  }
}
