/**
 * Strict IPC input validation for Phase 8 Step 44 task routing.
 * Rejects hidden scores, arbitrary route targets, or unsafe fields from renderer.
 */
import type { TaskRequestCreateInput } from '../../shared/task-request-contracts.js';

export function validateTaskRequestCreateInput(raw: unknown): TaskRequestCreateInput {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Task request payload must be an object.');
  }
  const obj = raw as Record<string, unknown>;
  if (typeof obj['request_text'] !== 'string' || !obj['request_text'].trim()) {
    throw new Error('request_text is required.');
  }
  if (obj['request_text'].length > 32_000) {
    throw new Error('request_text exceeds 32,000 characters.');
  }
  if (obj['request_text'].includes('\u0000')) {
    throw new Error('request_text must not contain NUL characters.');
  }
  if ('score' in obj || 'routing_score' in obj || 'is_safe' in obj) {
    throw new Error('Renderer cannot supply routing scores or safety overrides.');
  }
  const result: TaskRequestCreateInput = { request_text: obj['request_text'] };
  if (typeof obj['project_id'] === 'string') result.project_id = obj['project_id'];
  if (typeof obj['workspace_id'] === 'string') result.workspace_id = obj['workspace_id'];
  if (typeof obj['session_id'] === 'string') result.session_id = obj['session_id'];
  if (typeof obj['request_origin'] === 'string') {
    result.request_origin = obj['request_origin'] as NonNullable<TaskRequestCreateInput['request_origin']>;
  }
  if (typeof obj['requested_output_kind'] === 'string') {
    result.requested_output_kind = obj['requested_output_kind'] as NonNullable<
      TaskRequestCreateInput['requested_output_kind']
    >;
  }
  if (typeof obj['explicit_provider_preference'] === 'string') {
    result.explicit_provider_preference = obj['explicit_provider_preference'];
  }
  if (typeof obj['explicit_local_preference'] === 'boolean') {
    result.explicit_local_preference = obj['explicit_local_preference'];
  }
  if (typeof obj['allow_external_processing'] === 'boolean') {
    result.allow_external_processing = obj['allow_external_processing'];
  }
  return result;
}

export function validateIdArg(id: unknown, label = 'id'): string {
  if (typeof id !== 'string' || !id.trim() || id.length > 128) {
    throw new Error(`Invalid ${label}.`);
  }
  return id.trim();
}

export function validateRevisionArg(rev: unknown): number {
  if (typeof rev !== 'number' || !Number.isInteger(rev) || rev < 1) {
    throw new Error('expectedRevision must be a positive integer.');
  }
  return rev;
}
