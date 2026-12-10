import { describe, expect, it } from 'vitest';
import { GenerationIpcChannels } from '../src/shared/generation-ipc-channels.js';
import {
  GENERATION_OUTPUT_LIMITS,
  GENERATION_PARSER_LIMITS,
} from '../src/shared/generation-contracts.js';

describe('Step 36 shared generation contracts', () => {
  it('defines 4 unique generation IPC channels', () => {
    const vals = Object.values(GenerationIpcChannels);
    expect(vals).toHaveLength(4);
    expect(new Set(vals).size).toBe(4);
  });

  it('enforces parser and output limits', () => {
    expect(GENERATION_PARSER_LIMITS.MAX_SSE_LINE_BYTES).toBe(16 * 1024);
    expect(GENERATION_PARSER_LIMITS.MAX_EVENT_BYTES).toBe(128 * 1024);
    expect(GENERATION_PARSER_LIMITS.MAX_INCOMPLETE_BUFFER_BYTES).toBe(256 * 1024);
    expect(GENERATION_PARSER_LIMITS.MAX_RENDERER_EVENTS_PER_SEC).toBe(20);
    expect(GENERATION_OUTPUT_LIMITS.MAX_GENERATED_TOKENS).toBe(2_048);
    expect(GENERATION_OUTPUT_LIMITS.MAX_ASSEMBLED_UTF8_BYTES).toBe(256 * 1024);
  });
});
