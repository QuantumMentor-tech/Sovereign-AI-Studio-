/**
 * Incremental SSE chunk parser — Step 23.
 * Handles split chunks, CRLF and LF, oversized lines.
 * Emits validated JobEventEnvelope objects.
 */
import type { JobEventEnvelope } from '../../shared/job-event-contracts.js';
import { isJobEventEnvelope } from '../../shared/job-event-contracts.js';

const MAX_LINE_BYTES = 16 * 1024;        // 16 KiB
const MAX_EVENT_DATA_BYTES = 64 * 1024;  // 64 KiB
const MAX_BUFFER_BYTES = 128 * 1024;     // 128 KiB

export interface ParsedSseEvent {
  id?: string;
  event?: string;
  data?: string;
}

export class SseLineParser {
  private _buffer = '';
  private _currentEvent: Partial<ParsedSseEvent> = {};

  /** Feed a raw text chunk. Returns fully parsed events. */
  feed(chunk: string): Array<ParsedSseEvent | 'heartbeat'> {
    this._buffer += chunk;

    // Guard against buffer overflow
    if (this._buffer.length > MAX_BUFFER_BYTES) {
      this._buffer = '';
      this._currentEvent = {};
      return [];
    }

    const results: Array<ParsedSseEvent | 'heartbeat'> = [];
    let pos = 0;

    while (pos < this._buffer.length) {
      const nlPos = this._buffer.indexOf('\n', pos);
      if (nlPos === -1) break; // Incomplete line

      const rawLine = this._buffer.slice(pos, nlPos);
      pos = nlPos + 1;

      // Strip CRLF
      const line = rawLine.endsWith('\r') ? rawLine.slice(0, -1) : rawLine;

      if (line.length > MAX_LINE_BYTES) {
        // Oversized line — skip and reset current event
        this._currentEvent = {};
        continue;
      }

      if (line === '') {
        // Blank line = end of event
        const evt = { ...this._currentEvent };
        this._currentEvent = {};
        if (evt.data !== undefined) {
          results.push(evt as ParsedSseEvent);
        }
      } else if (line.startsWith(': ')) {
        // Comment/heartbeat
        results.push('heartbeat');
      } else if (line.startsWith('id:')) {
        this._currentEvent.id = line.slice(3).trim();
      } else if (line.startsWith('event:')) {
        this._currentEvent.event = line.slice(6).trim();
      } else if (line.startsWith('data:')) {
        const dataStr = line.slice(5).trim();
        if (dataStr.length > MAX_EVENT_DATA_BYTES) continue;
        this._currentEvent.data = (this._currentEvent.data ?? '') + dataStr;
      }
    }

    this._buffer = this._buffer.slice(pos);
    return results;
  }

  reset(): void {
    this._buffer = '';
    this._currentEvent = {};
  }
}

/** Parse a raw SSE event into a validated JobEventEnvelope. */
export function parseSseEvent(evt: ParsedSseEvent): JobEventEnvelope | null {
  if (!evt.data) return null;
  let parsed: unknown;
  try {
    parsed = JSON.parse(evt.data);
  } catch {
    return null;
  }
  if (!isJobEventEnvelope(parsed)) return null;
  // Extra safety: no sensitive fields
  const v = parsed as unknown as Record<string, unknown>;
  if ('token' in v || 'auth' in v) return null;
  return parsed as JobEventEnvelope;
}
