/**
 * Strict IPC validation for Phase 8 Step 48 Authorization & Approvals.
 * Rejects renderer scope widening, permission injection, or condition tampering.
 */
import type { ApproveApprovalInput } from '../../shared/approval-contracts.js';

const ALLOWED_CONDITIONS = new Set([
  'max_input_tokens',
  'max_output_tokens',
  'max_cost_minor_units',
  'selected_provider_id',
  'selected_profile_id',
  'no_fallback',
  'local_only_fallback',
  'no_persistent_write',
  'require_output_review',
]);

export function validateAuthId(raw: unknown, label = 'id'): string {
  if (typeof raw !== 'string' || !raw.trim() || raw.length > 128) {
    throw new Error(`Invalid ${label}.`);
  }
  return raw.trim();
}

export function validateApproveInput(raw: unknown): ApproveApprovalInput {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw new Error('Approval input must be an object.');
  }
  const obj = raw as Record<string, unknown>;
  if ('permissions' in obj || 'resource_scopes' in obj || 'granted_permissions' in obj) {
    throw new Error('Renderer cannot widen permissions or resource scopes.');
  }
  const rev = obj['expected_revision'];
  if (typeof rev !== 'number' || !Number.isInteger(rev) || rev < 1) {
    throw new Error('expected_revision must be a positive integer.');
  }
  if (obj['confirmation'] !== true) {
    throw new Error('Explicit confirmation=true is required.');
  }
  const out: ApproveApprovalInput = {
    expected_revision: rev,
    confirmation: true,
  };
  if (typeof obj['approval_scope'] === 'string') {
    out.approval_scope = obj['approval_scope'] as NonNullable<ApproveApprovalInput['approval_scope']>;
  }
  if (obj['machine_enforceable_conditions'] && typeof obj['machine_enforceable_conditions'] === 'object') {
    const conds = obj['machine_enforceable_conditions'] as Record<string, unknown>;
    for (const k of Object.keys(conds)) {
      if (!ALLOWED_CONDITIONS.has(k)) {
        throw new Error(`Unsupported condition key: '${k}'.`);
      }
    }
    out.machine_enforceable_conditions = conds;
  }
  return out;
}
