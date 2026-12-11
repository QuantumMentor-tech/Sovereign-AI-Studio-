/**
 * Strict IPC validation for Phase 8 Step 45 planning operations.
 * Rejects renderer-supplied validation status or execution flags.
 */
import type {
  PlanDependencyAddRequest,
  PlanStepAddRequest,
} from '../../shared/plan-contracts.js';

export function validatePlanId(raw: unknown, label = 'planId'): string {
  if (typeof raw !== 'string' || !raw.trim() || raw.length > 128) {
    throw new Error(`Invalid ${label}.`);
  }
  return raw.trim();
}

export function validateStepAddRequest(raw: unknown): PlanStepAddRequest {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Step request must be an object.');
  }
  const obj = raw as Record<string, unknown>;
  if (typeof obj['title'] !== 'string' || !obj['title'].trim()) {
    throw new Error('Step title is required.');
  }
  if ('validation_result' in obj || 'is_valid' in obj) {
    throw new Error('Renderer cannot supply plan validation status.');
  }
  const out: PlanStepAddRequest = { title: obj['title'].trim().slice(0, 160) };
  if (typeof obj['description'] === 'string') out.description = obj['description'].slice(0, 2000);
  if (typeof obj['step_kind'] === 'string') {
    out.step_kind = obj['step_kind'] as NonNullable<PlanStepAddRequest['step_kind']>;
  }
  if (typeof obj['sequence_hint'] === 'number') out.sequence_hint = obj['sequence_hint'];
  if (typeof obj['risk_level'] === 'string') {
    out.risk_level = obj['risk_level'] as NonNullable<PlanStepAddRequest['risk_level']>;
  }
  if (typeof obj['requires_human_confirmation'] === 'boolean') {
    out.requires_human_confirmation = obj['requires_human_confirmation'];
  }
  if (typeof obj['requires_human_review'] === 'boolean') {
    out.requires_human_review = obj['requires_human_review'];
  }
  return out;
}

export function validateDependencyAddRequest(raw: unknown): PlanDependencyAddRequest {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Dependency request must be an object.');
  }
  const obj = raw as Record<string, unknown>;
  const pred = validatePlanId(obj['predecessor_step_id'], 'predecessor_step_id');
  const succ = validatePlanId(obj['successor_step_id'], 'successor_step_id');
  if (pred === succ) {
    throw new Error('Self-dependencies are not allowed.');
  }
  return { predecessor_step_id: pred, successor_step_id: succ };
}
