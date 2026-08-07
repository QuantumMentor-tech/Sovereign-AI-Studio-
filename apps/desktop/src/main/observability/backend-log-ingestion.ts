/**
 * Backend stderr ingestion — Step 24.
 * Parses valid JSON lines from backend stderr.
 * Redacts twice, adds source metadata, writes to sovereign-backend.jsonl.
 * Never forwards raw stderr to renderer or IPC.
 */
import { redactObject } from './log-redaction.js';
import { writeBackendLog } from './log-writer.js';

const MAX_LINE_BYTES = 32 * 1024;

/** Forbidden fields that must never appear in ingested backend logs. */
const FORBIDDEN_FIELDS = new Set([
  'authorization', 'token', 'secret', 'password',
  'api_key', 'apikey', 'credential', 'cookie', 'session',
  'pid', 'process_id',  // sanitize — we don't expose PID to renderer
]);

function stripForbiddenFields(record: Record<string, unknown>): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(record)) {
    if (!FORBIDDEN_FIELDS.has(k.toLowerCase())) {
      out[k] = v;
    }
  }
  return out;
}

/**
 * Process one line of backend stderr.
 * Parses JSON, redacts, strips forbidden fields, writes to backend log file.
 * Malformed lines are dropped safely.
 */
export function ingestBackendLogLine(rawLine: string): void {
  if (!rawLine.trim()) return;

  // Truncate oversized lines
  let line = rawLine;
  if (Buffer.byteLength(line, 'utf8') > MAX_LINE_BYTES) {
    line = line.slice(0, MAX_LINE_BYTES) + '...[truncated]';
  }

  let record: Record<string, unknown>;

  try {
    const parsed = JSON.parse(line);
    if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
      // Not an object — treat as plain message
      record = { event: line.slice(0, 256), source: 'backend-stderr' };
    } else {
      record = parsed as Record<string, unknown>;
    }
  } catch {
    // Not JSON — safe string-only record
    record = { event: line.slice(0, 256), source: 'backend-stderr' };
  }

  // Strip forbidden fields
  record = stripForbiddenFields(record);

  // Apply redaction
  const redacted = redactObject(record) as Record<string, unknown>;

  // Add source annotation
  redacted['_source'] = 'backend-stderr';
  redacted['_ingested_at'] = new Date().toISOString();

  writeBackendLog(redacted);
}
