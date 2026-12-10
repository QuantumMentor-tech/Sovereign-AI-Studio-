/**
 * Bounded SSE parser for private generation events — Step 36.
 * Enforces max SSE line (16 KiB), max event (128 KiB), max buffer (256 KiB).
 * Validates envelope shape and rejects malformed/oversized events.
 * Never logs delta text.
 */
import {
  GENERATION_PARSER_LIMITS,
  validateGenerationEventEnvelope,
  type GenerationEventEnvelope,
} from '../../shared/generation-contracts.js';

export { validateGenerationEventEnvelope };

export class BoundedGenerationSseParser {
  private buffer = '';
  private dataLines: string[] = [];

  feed(chunk: string): GenerationEventEnvelope[] {
    if (!chunk) return [];
    const next = this.buffer + chunk;
    if (Buffer.byteLength(next, 'utf8') > GENERATION_PARSER_LIMITS.MAX_INCOMPLETE_BUFFER_BYTES) {
      this.reset();
      throw new Error('sse_buffer_overflow');
    }
    this.buffer = next;

    const events: GenerationEventEnvelope[] = [];
    while (true) {
      const nlIdx = this.buffer.indexOf('\n');
      if (nlIdx === -1) break;
      const line = this.buffer.slice(0, nlIdx).replace(/\r$/, '');
      this.buffer = this.buffer.slice(nlIdx + 1);

      if (Buffer.byteLength(line, 'utf8') > GENERATION_PARSER_LIMITS.MAX_SSE_LINE_BYTES) {
        this.dataLines = [];
        continue;
      }

      if (line === '') {
        if (this.dataLines.length > 0) {
          const joined = this.dataLines.join('\n');
          this.dataLines = [];
          if (Buffer.byteLength(joined, 'utf8') <= GENERATION_PARSER_LIMITS.MAX_EVENT_BYTES) {
            try {
              const parsed = JSON.parse(joined) as unknown;
              const env = validateGenerationEventEnvelope(parsed);
              if (env) events.push(env);
            } catch {
              // Ignore malformed JSON
            }
          }
        }
        continue;
      }

      if (line.startsWith(':')) continue;
      if (line.startsWith('data:')) {
        this.dataLines.push(line.slice(5).trimStart());
      }
    }
    return events;
  }

  reset(): void {
    this.buffer = '';
    this.dataLines = [];
  }
}
