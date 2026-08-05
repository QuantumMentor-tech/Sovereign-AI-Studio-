/**
 * Backend startup descriptor parser — Step 20.
 * Incrementally parses stdout chunks for the SOVEREIGN_BACKEND_READY descriptor.
 * Handles CRLF and LF. Enforces line-length limits.
 * Detects and rejects duplicate descriptors.
 * Supports timeout and cancellation.
 */
import { MAX_DESCRIPTOR_LINE_BYTES, parseDescriptorLine } from '../../shared/backend-protocol.js';
import type { BackendStartupDescriptor } from '../../shared/backend-protocol.js';

export interface StartupParserResult {
  readonly descriptor: BackendStartupDescriptor;
}

export class BackendStartupParser {
  private _buffer = '';
  private _descriptorFound = false;
  private _cancelled = false;
  private _resolve: ((r: StartupParserResult) => void) | null = null;
  private _reject: ((e: Error) => void) | null = null;
  private readonly _promise: Promise<StartupParserResult>;
  private _timeoutId: ReturnType<typeof setTimeout> | null = null;
  private readonly _expectedPid: number | undefined;

  constructor(expectedPid?: number) {
    this._expectedPid = expectedPid;
    this._promise = new Promise<StartupParserResult>((res, rej) => {
      this._resolve = res;
      this._reject = rej;
    });
  }

  get promise(): Promise<StartupParserResult> {
    return this._promise;
  }

  /** Feed a raw stdout chunk. Call repeatedly as data arrives. */
  feedChunk(chunk: Buffer | string): void {
    if (this._cancelled || this._descriptorFound) return;

    this._buffer += typeof chunk === 'string' ? chunk : chunk.toString('utf8');

    let newlineIdx: number;
    // Process all complete lines
    while ((newlineIdx = this._findNewline()) !== -1) {
      const line = this._buffer.slice(0, newlineIdx).replace(/\r$/, '');
      this._buffer = this._buffer.slice(newlineIdx + 1);

      if (line.length > MAX_DESCRIPTOR_LINE_BYTES) {
        // Oversized line — skip silently (potential protocol failure logged by caller)
        continue;
      }

      this._processLine(line);
      if (this._descriptorFound) return;
    }

    // Guard against buffer growing without newlines (oversized chunk)
    if (this._buffer.length > MAX_DESCRIPTOR_LINE_BYTES * 2) {
      this._buffer = '';
    }
  }

  private _findNewline(): number {
    return this._buffer.indexOf('\n');
  }

  private _processLine(line: string): void {
    if (this._descriptorFound) return;

    const descriptor = parseDescriptorLine(line, this._expectedPid);
    if (descriptor !== null) {
      if (this._descriptorFound) {
        // Duplicate — reject
        this._finalize(null, new Error('backend_duplicate_ready_descriptor'));
        return;
      }
      this._descriptorFound = true;
      this._cancelTimeout();
      this._finalize({ descriptor }, null);
    }
    // Other stdout lines: silently ignored (not logged to avoid echoing sensitive data)
  }

  /** Start the timeout. Rejects the promise if descriptor is not received in time. */
  startTimeout(ms: number): void {
    this._cancelTimeout();
    this._timeoutId = setTimeout(() => {
      if (!this._descriptorFound && !this._cancelled) {
        this._finalize(null, new Error('backend_start_timeout'));
      }
    }, ms);
    // Use unref so timer doesn't keep process alive
    if (this._timeoutId && typeof (this._timeoutId as NodeJS.Timeout).unref === 'function') {
      (this._timeoutId as NodeJS.Timeout).unref();
    }
  }

  /** Cancel the parser (e.g., process was killed before descriptor arrived). */
  cancel(reason: string): void {
    if (this._cancelled || this._descriptorFound) return;
    this._cancelled = true;
    this._cancelTimeout();
    this._finalize(null, new Error(reason));
  }

  private _cancelTimeout(): void {
    if (this._timeoutId !== null) {
      clearTimeout(this._timeoutId);
      this._timeoutId = null;
    }
  }

  private _finalize(result: StartupParserResult | null, error: Error | null): void {
    if (error !== null) {
      this._reject?.(error);
    } else if (result !== null) {
      this._resolve?.(result);
    }
    this._resolve = null;
    this._reject = null;
  }
}
