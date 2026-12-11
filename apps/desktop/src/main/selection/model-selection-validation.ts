/**
 * Strict IPC validation for Phase 8 Step 47 Model Selection.
 * Rejects renderer-supplied score weights or arbitrary target IDs.
 */
import type { CreateSelectionRequestInput } from '../../shared/model-selection-contracts.js';

export function validateSelectionId(raw: unknown, label = 'id'): string {
  if (typeof raw !== 'string' || !raw.trim() || raw.length > 128) {
    throw new Error(`Invalid ${label}.`);
  }
  return raw.trim();
}

export function validateCreateSelectionInput(raw: unknown): CreateSelectionRequestInput {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Selection input must be an object.');
  }
  const obj = raw as Record<string, unknown>;
  if ('factor_weights' in obj || 'score_weights' in obj || 'execution_target_id' in obj) {
    throw new Error('Renderer cannot supply scoring weights or arbitrary target IDs.');
  }
  const agentId = validateSelectionId(obj['agent_id'], 'agent_id');
  const skillId = validateSelectionId(obj['skill_id'], 'skill_id');
  const out: CreateSelectionRequestInput = { agent_id: agentId, skill_id: skillId };
  if (typeof obj['required_input_tokens'] === 'number') {
    out.required_input_tokens = obj['required_input_tokens'];
  }
  if (typeof obj['requested_output_tokens'] === 'number') {
    out.requested_output_tokens = obj['requested_output_tokens'];
  }
  return out;
}
