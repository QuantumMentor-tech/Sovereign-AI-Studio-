/**
 * Shared streaming generation & cancellation contracts — Step 36.
 * Never exposes backend token, host, port, PIDs, model paths, or raw stderr.
 */
import type { SessionGenerateRequest } from './session-contracts.js';

export type GenerationState =
  | 'queued'
  | 'preparing'
  | 'streaming'
  | 'cancelling'
  | 'completed'
  | 'cancelled'
  | 'failed'
  | 'timed-out';

export type GenerationEventType =
  | 'generation.created'
  | 'generation.preparing'
  | 'generation.started'
  | 'generation.delta'
  | 'generation.metrics'
  | 'generation.completed'
  | 'generation.cancelled'
  | 'generation.failed'
  | 'generation.snapshot'
  | 'generation.stream-reset';

export const GENERATION_PARSER_LIMITS = {
  MAX_SSE_LINE_BYTES: 16 * 1024,
  MAX_EVENT_BYTES: 128 * 1024,
  MAX_INCOMPLETE_BUFFER_BYTES: 256 * 1024,
  MAX_RENDERER_EVENTS_PER_SEC: 20,
} as const;

export const GENERATION_OUTPUT_LIMITS = {
  MAX_GENERATED_TOKENS: 2_048,
  MAX_ASSEMBLED_UTF8_BYTES: 256 * 1024,
  MAX_DURATION_SECONDS: 600,
  MAX_INACTIVITY_SECONDS: 120,
} as const;

export interface GenerationDeltaPayload {
  readonly text_delta: string;
  readonly character_offset: number;
  readonly generation_sequence: number;
}

export interface GenerationSnapshot {
  readonly generation_run_id: string;
  readonly session_id: string;
  readonly state: GenerationState;
  readonly assembled_text: string;
  readonly latest_sequence: number;
  readonly started_at: string | null;
  readonly updated_at: string;
  readonly finish_reason: string | null;
  readonly generated_token_count: number | null;
  readonly time_to_first_token_ms: number | null;
  readonly tokens_per_second: number | null;
  readonly safe_error: string | null;
}

export interface GenerationEventEnvelope {
  readonly event_id: number;
  readonly event_type: GenerationEventType;
  readonly backend_session_id: string;
  readonly generation_run_id: string;
  readonly session_id: string;
  readonly generation_sequence: number;
  readonly occurred_at: string;
  readonly payload: Readonly<Record<string, unknown>>;
}

export type GenerationStartRequest = SessionGenerateRequest;

export type GenerationBridgeResult<T> = T | { readonly error: string };

const VALID_GENERATION_EVENT_TYPES = new Set<GenerationEventType>([
  'generation.created',
  'generation.preparing',
  'generation.started',
  'generation.delta',
  'generation.metrics',
  'generation.completed',
  'generation.cancelled',
  'generation.failed',
  'generation.snapshot',
  'generation.stream-reset',
]);

export function validateGenerationEventEnvelope(raw: unknown): GenerationEventEnvelope | null {
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) return null;
  const obj = raw as Record<string, unknown>;
  if (typeof obj.event_id !== 'number' || !Number.isInteger(obj.event_id) || obj.event_id < 1) return null;
  if (typeof obj.event_type !== 'string' || !VALID_GENERATION_EVENT_TYPES.has(obj.event_type as GenerationEventType)) return null;
  if (typeof obj.backend_session_id !== 'string' || !obj.backend_session_id) return null;
  if (typeof obj.generation_run_id !== 'string') return null;
  if (typeof obj.session_id !== 'string') return null;
  if (typeof obj.generation_sequence !== 'number' || !Number.isInteger(obj.generation_sequence) || obj.generation_sequence < 0) return null;
  if (typeof obj.occurred_at !== 'string' || !obj.occurred_at) return null;
  if (typeof obj.payload !== 'object' || obj.payload === null || Array.isArray(obj.payload)) return null;

  return {
    event_id: obj.event_id,
    event_type: obj.event_type as GenerationEventType,
    backend_session_id: obj.backend_session_id,
    generation_run_id: obj.generation_run_id,
    session_id: obj.session_id,
    generation_sequence: obj.generation_sequence,
    occurred_at: obj.occurred_at,
    payload: obj.payload as Readonly<Record<string, unknown>>,
  };
}
