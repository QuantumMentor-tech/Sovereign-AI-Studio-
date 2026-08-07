/**
 * Local log rotation — Step 24.
 * Node stdlib only. No external packages. Serialized writes. Never uploads.
 * Max active file: 5 MiB. Max rotated files: 5. Max line: 32 KiB.
 */
import * as fs from 'node:fs';
import * as path from 'node:path';

export const MAX_FILE_BYTES = 5 * 1024 * 1024;   // 5 MiB
export const MAX_ROTATED_FILES = 5;
export const MAX_LINE_BYTES = 32 * 1024;          // 32 KiB

export type LogSinkStatus = 'healthy' | 'degraded';

export class LogRotation {
  private readonly _basePath: string;
  private _status: LogSinkStatus = 'healthy';
  private _writing = false;
  private _queue: string[] = [];

  constructor(basePath: string) {
    this._basePath = basePath;
  }

  get status(): LogSinkStatus { return this._status; }

  /** Write a log line. Serialized. Never throws. */
  writeLine(line: string): void {
    // Hard cap per line
    const safeBytes = Buffer.byteLength(line, 'utf8');
    let safeLine = line;
    if (safeBytes > MAX_LINE_BYTES) {
      safeLine = line.slice(0, MAX_LINE_BYTES - 32) + '...[truncated]';
    }
    this._queue.push(safeLine + '\n');
    if (!this._writing) {
      void this._flush();
    }
  }

  private async _flush(): Promise<void> {
    this._writing = true;
    while (this._queue.length > 0) {
      const line = this._queue.shift()!;
      try {
        this._rotateIfNeeded();
        fs.appendFileSync(this._basePath, line, 'utf8');
        this._status = 'healthy';
      } catch {
        this._status = 'degraded';
        // Drop the line — never retry in a tight loop
      }
    }
    this._writing = false;
  }

  private _rotateIfNeeded(): void {
    try {
      const stat = fs.statSync(this._basePath);
      if (stat.size < MAX_FILE_BYTES) return;
    } catch {
      return; // File doesn't exist yet — that's fine
    }

    // Rotate: sovereign-main.5.jsonl deleted, 4→5, 3→4, ... 1→2, base→1
    try {
      const oldest = `${this._basePath}.${MAX_ROTATED_FILES}`;
      if (fs.existsSync(oldest)) fs.unlinkSync(oldest);
      for (let i = MAX_ROTATED_FILES - 1; i >= 1; i--) {
        const src = `${this._basePath}.${i}`;
        const dst = `${this._basePath}.${i + 1}`;
        if (fs.existsSync(src)) fs.renameSync(src, dst);
      }
      fs.renameSync(this._basePath, `${this._basePath}.1`);
    } catch {
      this._status = 'degraded';
    }
  }
}
