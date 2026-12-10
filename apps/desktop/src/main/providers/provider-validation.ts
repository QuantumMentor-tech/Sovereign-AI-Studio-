/**
 * Validation helpers for external provider IPC inputs — Step 38.
 */
import type { ProviderGenerateRequestInput, ProviderMessageInput } from '../../shared/provider-contracts.js';

const PROVIDER_ID_RE = /^[a-z0-9][a-z0-9-]{1,63}$/;
const SAFE_ID_RE = /^[a-zA-Z0-9._:-]{1,256}$/;
const ALLOWED_ROLES = new Set(['system', 'user', 'assistant']);

export function validateProviderId(raw: unknown): string | null {
  if (typeof raw !== 'string') return null;
  const trimmed = raw.trim();
  return PROVIDER_ID_RE.test(trimmed) ? trimmed : null;
}

export function validateSafeId(raw: unknown): string | null {
  if (typeof raw !== 'string') return null;
  const trimmed = raw.trim();
  return SAFE_ID_RE.test(trimmed) ? trimmed : null;
}

export function validateCredentialInput(raw: unknown): string | null | undefined {
  if (raw === null || raw === '') return null;
  if (typeof raw !== 'string') return undefined;
  const trimmed = raw.trim();
  if (!trimmed) return null;
  if (trimmed.length > 4096) return undefined;
  for (let i = 0; i < trimmed.length; i++) {
    if (trimmed.charCodeAt(i) < 32) return undefined;
  }
  return trimmed;
}

export function validateGenerateRequest(raw: unknown): ProviderGenerateRequestInput | null {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return null;
  const obj = raw as Record<string, unknown>;
  if (obj.explicit_user_confirmed !== true) return null;
  const modelId = validateSafeId(obj.model_id);
  if (!modelId) return null;
  if (!Array.isArray(obj.messages) || obj.messages.length === 0 || obj.messages.length > 100) {
    return null;
  }
  const messages: ProviderMessageInput[] = [];
  for (const m of obj.messages) {
    if (!m || typeof m !== 'object' || Array.isArray(m)) return null;
    const msgObj = m as Record<string, unknown>;
    if (typeof msgObj.role !== 'string' || !ALLOWED_ROLES.has(msgObj.role)) return null;
    if (typeof msgObj.content !== 'string' || msgObj.content.length === 0 || msgObj.content.length > 32000) {
      return null;
    }
    if (msgObj.content_type !== undefined && msgObj.content_type !== 'text') return null;
    messages.push({
      role: msgObj.role as 'system' | 'user' | 'assistant',
      content: msgObj.content,
      content_type: 'text',
    });
  }

  return {
    model_id: modelId,
    messages,
    explicit_user_confirmed: true,
    ...(typeof obj.system_instruction === 'string' ? { system_instruction: obj.system_instruction } : {}),
    ...(typeof obj.maximum_output_tokens === 'number' ? { maximum_output_tokens: obj.maximum_output_tokens } : {}),
    ...(typeof obj.temperature === 'number' ? { temperature: obj.temperature } : {}),
    ...(typeof obj.top_p === 'number' ? { top_p: obj.top_p } : {}),
    ...(typeof obj.top_k === 'number' ? { top_k: obj.top_k } : {}),
    ...(obj.response_format === 'text' || obj.response_format === 'json-object'
      ? { response_format: obj.response_format }
      : {}),
    ...(typeof obj.seed === 'number' ? { seed: obj.seed } : {}),
    ...(typeof obj.request_id === 'string' ? { request_id: obj.request_id } : {}),
  };
}
