/**
 * Runtime IPC payload validation — Step 33.
 * Validates all renderer-supplied inputs before forwarding to backend.
 * No executable paths, flags, or environment accepted from renderer.
 */
import type { GenerateOnceRequest } from '../../shared/runtime-contracts.js';

const MAX_PROMPT_CHARS = 4000;
const MAX_NEW_TOKENS = 128;
const MIN_TEMPERATURE = 0.0;
const MAX_TEMPERATURE = 2.0;

// Fixed smoke test prompt — not user-controlled
export const FIXED_SMOKE_TEST_PROMPT = 'Return the single word READY.';

export function validateGenerateOnceRequest(
  value: unknown,
): GenerateOnceRequest | null {
  if (typeof value !== 'object' || value === null) return null;
  const v = value as Record<string, unknown>;

  if (typeof v.model_id !== 'string' || !v.model_id) return null;
  if (typeof v.adapter_id !== 'string' || !v.adapter_id) return null;
  if (typeof v.prompt !== 'string' || !v.prompt) return null;

  const prompt = v.prompt.slice(0, MAX_PROMPT_CHARS);

  let maximum_new_tokens = 32;
  if (typeof v.maximum_new_tokens === 'number') {
    maximum_new_tokens = Math.max(1, Math.min(Math.floor(v.maximum_new_tokens), MAX_NEW_TOKENS));
  }

  let temperature = 0.7;
  if (typeof v.temperature === 'number') {
    temperature = Math.max(MIN_TEMPERATURE, Math.min(v.temperature, MAX_TEMPERATURE));
  }

  let seed: number | null = null;
  if (typeof v.seed === 'number') {
    seed = Math.floor(v.seed);
  }

  return {
    model_id: v.model_id,
    adapter_id: v.adapter_id,
    prompt,
    maximum_new_tokens,
    temperature,
    seed,
  };
}

export function validateModelId(value: unknown): string | null {
  if (typeof value !== 'string' || !value) return null;
  return value;
}

export function validateAdapterId(value: unknown): string | null {
  if (typeof value !== 'string' || !value) return null;
  return value;
}
