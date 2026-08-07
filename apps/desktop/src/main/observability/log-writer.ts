/**
 * Structured JSONL log writer for Electron main — Step 24.
 * Writes to sovereign-main.jsonl and sovereign-backend.jsonl.
 * Applies redaction before serialization. Never uploads.
 */
import * as path from 'node:path';
import { app } from 'electron';
import { LogRotation } from './log-rotation.js';
import { redactObject } from './log-redaction.js';

export type LogLevel = 'info' | 'warn' | 'error' | 'debug';

let _mainLog: LogRotation | null = null;
let _backendLog: LogRotation | null = null;
let _initialized = false;

function getLogDir(): string {
  try {
    return app.getPath('logs');
  } catch {
    return '.';
  }
}

export function initLogWriter(): void {
  if (_initialized) return;
  _initialized = true;
  const dir = getLogDir();
  _mainLog = new LogRotation(path.join(dir, 'sovereign-main.jsonl'));
  _backendLog = new LogRotation(path.join(dir, 'sovereign-backend.jsonl'));
}

export function getLogSinkStatus(): { main: string; backend: string } {
  return {
    main: _mainLog?.status ?? 'degraded',
    backend: _backendLog?.status ?? 'degraded',
  };
}

export function writeMainLog(
  level: LogLevel,
  event: string,
  fields: Record<string, unknown> = {},
): void {
  if (_mainLog === null) return;
  try {
    const entry = redactObject({
      timestamp: new Date().toISOString(),
      level,
      service: 'sovereign-desktop',
      event,
      ...fields,
    }) as Record<string, unknown>;
    _mainLog.writeLine(JSON.stringify(entry));
  } catch {
    // Never crash on logging failure
  }
}

/** Write a redacted backend stderr line to sovereign-backend.jsonl. */
export function writeBackendLog(record: Record<string, unknown>): void {
  if (_backendLog === null) return;
  try {
    const redacted = redactObject(record) as Record<string, unknown>;
    _backendLog.writeLine(JSON.stringify(redacted));
  } catch {
    // Never crash
  }
}
