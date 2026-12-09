/**
 * Main-process payload validation for Step 35 (templates, presets, sessions, context preview, generation).
 * Allowlisted fields only. Rejects control chars, out-of-range numbers, and unknown keys.
 */
import {
  PROMPT_TEMPLATE_LIMITS,
  type PromptTemplateCreateRequest,
  type PromptTemplateKind,
  type PromptTemplateListFilter,
  type PromptTemplateUpdateRequest,
} from '../../shared/prompt-template-contracts.js';
import {
  GENERATION_PRESET_LIMITS,
  type GenerationPresetCreateRequest,
  type GenerationPresetListFilter,
  type GenerationPresetUpdateRequest,
  type PresetCompatibilityRequest,
} from '../../shared/generation-preset-contracts.js';
import {
  SESSION_LIMITS,
  type ContextPreviewRequest,
  type ContextStrategy,
  type GenerationSessionCreateRequest,
  type GenerationSessionListFilter,
  type GenerationSessionUpdateRequest,
  type SessionGenerateRequest,
} from '../../shared/session-contracts.js';

const SAFE_ID_RE = /^[a-zA-Z0-9._:-]{1,128}$/;
const TEMPLATE_KINDS = new Set<PromptTemplateKind>(['system', 'instruction', 'user']);
const CONTEXT_STRATEGIES = new Set<ContextStrategy>([
  'automatic-window',
  'recent-messages',
  'manual-selection',
]);

function isRecord(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

function hasUnsafeControlChars(text: string): boolean {
  for (let i = 0; i < text.length; i += 1) {
    const code = text.charCodeAt(i);
    if ((code < 0x20 && code !== 0x09 && code !== 0x0a && code !== 0x0d) || code === 0x7f) {
      return true;
    }
  }
  return false;
}

export function validateSafeId(v: unknown): string | null {
  if (typeof v !== 'string') return null;
  const trimmed = v.trim();
  return SAFE_ID_RE.test(trimmed) ? trimmed : null;
}

export function validateRevision(v: unknown): number | null {
  if (typeof v !== 'number' || !Number.isInteger(v) || v < 1) return null;
  return v;
}

function validateSafeText(v: unknown, minLen: number, maxLen: number): string | null {
  if (typeof v !== 'string') return null;
  if (hasUnsafeControlChars(v)) return null;
  if (v.length < minLen || v.length > maxLen) return null;
  return v;
}

export function validatePromptTemplateFilter(raw: unknown): PromptTemplateListFilter | null {
  if (raw === undefined || raw === null) return {};
  if (!isRecord(raw)) return null;
  const out: Record<string, unknown> = {};
  if (raw.project_id !== undefined) {
    const pid = validateSafeId(raw.project_id);
    if (!pid) return null;
    out.project_id = pid;
  }
  if (raw.workspace_id !== undefined) {
    const wid = validateSafeId(raw.workspace_id);
    if (!wid) return null;
    out.workspace_id = wid;
  }
  if (raw.template_kind !== undefined) {
    if (typeof raw.template_kind !== 'string' || !TEMPLATE_KINDS.has(raw.template_kind as PromptTemplateKind)) return null;
    out.template_kind = raw.template_kind;
  }
  if (raw.include_archived !== undefined) {
    if (typeof raw.include_archived !== 'boolean') return null;
    out.include_archived = raw.include_archived;
  }
  if (raw.limit !== undefined) {
    if (typeof raw.limit !== 'number' || !Number.isInteger(raw.limit) || raw.limit < 1 || raw.limit > 200) return null;
    out.limit = raw.limit;
  }
  return out as PromptTemplateListFilter;
}

export function validatePromptTemplateCreate(raw: unknown): PromptTemplateCreateRequest | null {
  if (!isRecord(raw)) return null;
  const project_id = validateSafeId(raw.project_id);
  if (!project_id) return null;
  const workspace_id = raw.workspace_id === undefined || raw.workspace_id === null ? null : validateSafeId(raw.workspace_id);
  if (raw.workspace_id !== undefined && raw.workspace_id !== null && !workspace_id) return null;
  const name = typeof raw.name === 'string' ? validateSafeText(raw.name.trim(), 1, PROMPT_TEMPLATE_LIMITS.NAME_MAX) : null;
  if (!name) return null;
  const description = raw.description === undefined || raw.description === null
    ? null
    : validateSafeText(String(raw.description).trim(), 0, PROMPT_TEMPLATE_LIMITS.DESCRIPTION_MAX);
  if (raw.description !== undefined && raw.description !== null && description === null) return null;
  if (typeof raw.template_kind !== 'string' || !TEMPLATE_KINDS.has(raw.template_kind as PromptTemplateKind)) return null;
  const content = validateSafeText(raw.content, 1, PROMPT_TEMPLATE_LIMITS.CONTENT_MAX);
  if (!content || !content.trim()) return null;

  return {
    project_id,
    workspace_id,
    name,
    description,
    template_kind: raw.template_kind as PromptTemplateKind,
    content,
  };
}

export function validatePromptTemplateUpdate(raw: unknown): PromptTemplateUpdateRequest | null {
  if (!isRecord(raw)) return null;
  const expected_revision = validateRevision(raw.expected_revision);
  if (!expected_revision) return null;
  const out: Record<string, unknown> = { expected_revision };

  if (raw.name !== undefined) {
    const name = typeof raw.name === 'string' ? validateSafeText(raw.name.trim(), 1, PROMPT_TEMPLATE_LIMITS.NAME_MAX) : null;
    if (!name) return null;
    out.name = name;
  }
  if (raw.description !== undefined) {
    if (raw.description === null) out.description = null;
    else {
      const desc = typeof raw.description === 'string'
        ? validateSafeText(raw.description.trim(), 0, PROMPT_TEMPLATE_LIMITS.DESCRIPTION_MAX)
        : null;
      if (desc === null) return null;
      out.description = desc;
    }
  }
  if (raw.template_kind !== undefined) {
    if (typeof raw.template_kind !== 'string' || !TEMPLATE_KINDS.has(raw.template_kind as PromptTemplateKind)) return null;
    out.template_kind = raw.template_kind;
  }
  if (raw.content !== undefined) {
    const content = validateSafeText(raw.content, 1, PROMPT_TEMPLATE_LIMITS.CONTENT_MAX);
    if (!content || !content.trim()) return null;
    out.content = content;
  }
  return out as unknown as PromptTemplateUpdateRequest;
}

function validateStopSequences(raw: unknown): string[] | null {
  if (!Array.isArray(raw) || raw.length > GENERATION_PRESET_LIMITS.STOP_SEQUENCES_MAX) return null;
  const out: string[] = [];
  for (const item of raw) {
    const s = validateSafeText(item, 1, GENERATION_PRESET_LIMITS.STOP_SEQUENCE_LENGTH_MAX);
    if (!s) return null;
    out.push(s);
  }
  return out;
}

export function validatePresetFilter(raw: unknown): GenerationPresetListFilter | null {
  if (raw === undefined || raw === null) return {};
  if (!isRecord(raw)) return null;
  const out: Record<string, unknown> = {};
  if (raw.project_id !== undefined) {
    const pid = validateSafeId(raw.project_id);
    if (!pid) return null;
    out.project_id = pid;
  }
  if (raw.workspace_id !== undefined) {
    const wid = validateSafeId(raw.workspace_id);
    if (!wid) return null;
    out.workspace_id = wid;
  }
  if (raw.include_archived !== undefined) {
    if (typeof raw.include_archived !== 'boolean') return null;
    out.include_archived = raw.include_archived;
  }
  return out as GenerationPresetListFilter;
}

export function validatePresetCreate(raw: unknown): GenerationPresetCreateRequest | null {
  if (!isRecord(raw)) return null;
  const project_id = validateSafeId(raw.project_id);
  if (!project_id) return null;
  const workspace_id = raw.workspace_id === undefined || raw.workspace_id === null ? null : validateSafeId(raw.workspace_id);
  if (raw.workspace_id !== undefined && raw.workspace_id !== null && !workspace_id) return null;
  const name = typeof raw.name === 'string' ? validateSafeText(raw.name.trim(), 1, GENERATION_PRESET_LIMITS.NAME_MAX) : null;
  if (!name) return null;
  const description = raw.description === undefined || raw.description === null
    ? null
    : typeof raw.description === 'string'
      ? validateSafeText(raw.description.trim(), 0, GENERATION_PRESET_LIMITS.DESCRIPTION_MAX)
      : null;
  if (raw.description !== undefined && raw.description !== null && description === null) return null;

  const {
    temperature, top_p, top_k, repetition_penalty, maximum_new_tokens, seed, stop_sequences,
  } = raw;
  if (typeof temperature !== 'number' || !Number.isFinite(temperature) || temperature < 0 || temperature > 2) return null;
  if (typeof top_p !== 'number' || !Number.isFinite(top_p) || top_p <= 0 || top_p > 1) return null;
  if (typeof top_k !== 'number' || !Number.isInteger(top_k) || top_k < 0 || top_k > 500) return null;
  if (typeof repetition_penalty !== 'number' || !Number.isFinite(repetition_penalty) || repetition_penalty < 0.5 || repetition_penalty > 2) return null;
  if (typeof maximum_new_tokens !== 'number' || !Number.isInteger(maximum_new_tokens) || maximum_new_tokens < 1 || maximum_new_tokens > 2048) return null;

  let cleanSeed: number | null = null;
  if (seed !== undefined && seed !== null) {
    if (typeof seed !== 'number' || !Number.isInteger(seed) || seed < 0 || seed > 2_147_483_647) return null;
    cleanSeed = seed;
  }
  const cleanStops = stop_sequences === undefined ? [] : validateStopSequences(stop_sequences);
  if (!cleanStops) return null;

  return {
    project_id,
    workspace_id,
    name,
    description,
    temperature,
    top_p,
    top_k,
    repetition_penalty,
    maximum_new_tokens,
    seed: cleanSeed,
    stop_sequences: cleanStops,
  };
}

export function validatePresetUpdate(raw: unknown): GenerationPresetUpdateRequest | null {
  if (!isRecord(raw)) return null;
  const expected_revision = validateRevision(raw.expected_revision);
  if (!expected_revision) return null;
  const out: Record<string, unknown> = { expected_revision };

  if (raw.name !== undefined) {
    const name = typeof raw.name === 'string' ? validateSafeText(raw.name.trim(), 1, GENERATION_PRESET_LIMITS.NAME_MAX) : null;
    if (!name) return null;
    out.name = name;
  }
  if (raw.description !== undefined) {
    if (raw.description === null) out.description = null;
    else {
      const desc = typeof raw.description === 'string'
        ? validateSafeText(raw.description.trim(), 0, GENERATION_PRESET_LIMITS.DESCRIPTION_MAX)
        : null;
      if (desc === null) return null;
      out.description = desc;
    }
  }
  if (raw.temperature !== undefined) {
    if (typeof raw.temperature !== 'number' || !Number.isFinite(raw.temperature) || raw.temperature < 0 || raw.temperature > 2) return null;
    out.temperature = raw.temperature;
  }
  if (raw.top_p !== undefined) {
    if (typeof raw.top_p !== 'number' || !Number.isFinite(raw.top_p) || raw.top_p <= 0 || raw.top_p > 1) return null;
    out.top_p = raw.top_p;
  }
  if (raw.top_k !== undefined) {
    if (typeof raw.top_k !== 'number' || !Number.isInteger(raw.top_k) || raw.top_k < 0 || raw.top_k > 500) return null;
    out.top_k = raw.top_k;
  }
  if (raw.repetition_penalty !== undefined) {
    if (typeof raw.repetition_penalty !== 'number' || !Number.isFinite(raw.repetition_penalty) || raw.repetition_penalty < 0.5 || raw.repetition_penalty > 2) return null;
    out.repetition_penalty = raw.repetition_penalty;
  }
  if (raw.maximum_new_tokens !== undefined) {
    if (typeof raw.maximum_new_tokens !== 'number' || !Number.isInteger(raw.maximum_new_tokens) || raw.maximum_new_tokens < 1 || raw.maximum_new_tokens > 2048) return null;
    out.maximum_new_tokens = raw.maximum_new_tokens;
  }
  if (raw.seed !== undefined && raw.seed !== null) {
    if (typeof raw.seed !== 'number' || !Number.isInteger(raw.seed) || raw.seed < 0 || raw.seed > 2_147_483_647) return null;
    out.seed = raw.seed;
  }
  if (raw.clear_seed === true) out.clear_seed = true;
  if (raw.stop_sequences !== undefined) {
    const stops = validateStopSequences(raw.stop_sequences);
    if (!stops) return null;
    out.stop_sequences = stops;
  }
  return out as unknown as GenerationPresetUpdateRequest;
}

export function validatePresetCompatibilityRequest(raw: unknown): PresetCompatibilityRequest | null {
  if (!isRecord(raw)) return null;
  const runtime_adapter_id = validateSafeId(raw.runtime_adapter_id);
  if (!runtime_adapter_id) return null;
  const model_profile_id = raw.model_profile_id === undefined || raw.model_profile_id === null
    ? null
    : validateSafeId(raw.model_profile_id);
  if (raw.model_profile_id !== undefined && raw.model_profile_id !== null && !model_profile_id) return null;
  return { runtime_adapter_id, model_profile_id };
}

export function validateSessionFilter(raw: unknown): GenerationSessionListFilter | null {
  if (raw === undefined || raw === null) return {};
  if (!isRecord(raw)) return null;
  const out: Record<string, unknown> = {};
  if (raw.project_id !== undefined) {
    const pid = validateSafeId(raw.project_id);
    if (!pid) return null;
    out.project_id = pid;
  }
  if (raw.workspace_id !== undefined) {
    const wid = validateSafeId(raw.workspace_id);
    if (!wid) return null;
    out.workspace_id = wid;
  }
  if (raw.model_id !== undefined) {
    const mid = validateSafeId(raw.model_id);
    if (!mid) return null;
    out.model_id = mid;
  }
  if (raw.search !== undefined) {
    const s = validateSafeText(raw.search, 0, 160);
    if (s === null) return null;
    out.search = s;
  }
  if (raw.include_archived !== undefined) {
    if (typeof raw.include_archived !== 'boolean') return null;
    out.include_archived = raw.include_archived;
  }
  if (raw.limit !== undefined) {
    if (typeof raw.limit !== 'number' || !Number.isInteger(raw.limit) || raw.limit < 1 || raw.limit > 100) return null;
    out.limit = raw.limit;
  }
  return out as GenerationSessionListFilter;
}

export function validateSessionCreate(raw: unknown): GenerationSessionCreateRequest | null {
  if (!isRecord(raw)) return null;
  const project_id = validateSafeId(raw.project_id);
  const model_id = validateSafeId(raw.model_id);
  const model_profile_id = validateSafeId(raw.model_profile_id);
  if (!project_id || !model_id || !model_profile_id) return null;

  const workspace_id = raw.workspace_id === undefined || raw.workspace_id === null ? null : validateSafeId(raw.workspace_id);
  if (raw.workspace_id !== undefined && raw.workspace_id !== null && !workspace_id) return null;

  const titleRaw = raw.title === undefined ? 'Untitled Session' : raw.title;
  const title = typeof titleRaw === 'string'
    ? validateSafeText(titleRaw.trim() || 'Untitled Session', 1, SESSION_LIMITS.TITLE_MAX)
    : null;
  if (!title) return null;

  const system_instruction = raw.system_instruction === undefined || raw.system_instruction === null
    ? null
    : validateSafeText(raw.system_instruction, 0, SESSION_LIMITS.SYSTEM_INSTRUCTION_MAX);
  if (raw.system_instruction !== undefined && raw.system_instruction !== null && system_instruction === null) return null;

  const prompt_template_id = raw.prompt_template_id === undefined || raw.prompt_template_id === null
    ? null
    : validateSafeId(raw.prompt_template_id);
  if (raw.prompt_template_id !== undefined && raw.prompt_template_id !== null && !prompt_template_id) return null;

  const generation_preset_id = raw.generation_preset_id === undefined || raw.generation_preset_id === null
    ? null
    : validateSafeId(raw.generation_preset_id);
  if (raw.generation_preset_id !== undefined && raw.generation_preset_id !== null && !generation_preset_id) return null;

  const strategy = raw.context_strategy === undefined ? 'automatic-window' : raw.context_strategy;
  if (typeof strategy !== 'string' || !CONTEXT_STRATEGIES.has(strategy as ContextStrategy)) return null;

  return {
    project_id,
    workspace_id,
    model_id,
    model_profile_id,
    title,
    system_instruction,
    prompt_template_id,
    generation_preset_id,
    context_strategy: strategy as ContextStrategy,
  };
}

export function validateSessionUpdate(raw: unknown): GenerationSessionUpdateRequest | null {
  if (!isRecord(raw)) return null;
  const expected_revision = validateRevision(raw.expected_revision);
  if (!expected_revision) return null;
  const out: Record<string, unknown> = { expected_revision };

  if (raw.workspace_id !== undefined && raw.workspace_id !== null) {
    const wid = validateSafeId(raw.workspace_id);
    if (!wid) return null;
    out.workspace_id = wid;
  }
  if (raw.clear_workspace === true) out.clear_workspace = true;
  if (raw.model_id !== undefined) {
    const mid = validateSafeId(raw.model_id);
    if (!mid) return null;
    out.model_id = mid;
  }
  if (raw.model_profile_id !== undefined) {
    const pid = validateSafeId(raw.model_profile_id);
    if (!pid) return null;
    out.model_profile_id = pid;
  }
  if (raw.title !== undefined) {
    const title = typeof raw.title === 'string' ? validateSafeText(raw.title.trim(), 1, SESSION_LIMITS.TITLE_MAX) : null;
    if (!title) return null;
    out.title = title;
  }
  if (raw.system_instruction !== undefined && raw.system_instruction !== null) {
    const sys = validateSafeText(raw.system_instruction, 0, SESSION_LIMITS.SYSTEM_INSTRUCTION_MAX);
    if (sys === null) return null;
    out.system_instruction = sys;
  }
  if (raw.clear_system_instruction === true) out.clear_system_instruction = true;
  if (raw.prompt_template_id !== undefined && raw.prompt_template_id !== null) {
    const tid = validateSafeId(raw.prompt_template_id);
    if (!tid) return null;
    out.prompt_template_id = tid;
  }
  if (raw.clear_prompt_template === true) out.clear_prompt_template = true;
  if (raw.generation_preset_id !== undefined && raw.generation_preset_id !== null) {
    const pid = validateSafeId(raw.generation_preset_id);
    if (!pid) return null;
    out.generation_preset_id = pid;
  }
  if (raw.clear_generation_preset === true) out.clear_generation_preset = true;
  if (raw.context_strategy !== undefined) {
    if (typeof raw.context_strategy !== 'string' || !CONTEXT_STRATEGIES.has(raw.context_strategy as ContextStrategy)) return null;
    out.context_strategy = raw.context_strategy;
  }
  return out as unknown as GenerationSessionUpdateRequest;
}

export function validateContextPreviewRequest(raw: unknown): ContextPreviewRequest | null {
  if (raw === undefined || raw === null) return {};
  if (!isRecord(raw)) return null;
  const out: Record<string, unknown> = {};

  if (raw.draft_content !== undefined && raw.draft_content !== null) {
    const draft = validateSafeText(raw.draft_content, 0, SESSION_LIMITS.MESSAGE_CONTENT_MAX);
    if (draft === null) return null;
    out.draft_content = draft;
  }
  if (raw.context_strategy !== undefined && raw.context_strategy !== null) {
    if (typeof raw.context_strategy !== 'string' || !CONTEXT_STRATEGIES.has(raw.context_strategy as ContextStrategy)) return null;
    out.context_strategy = raw.context_strategy;
  }
  if (raw.recent_message_count !== undefined && raw.recent_message_count !== null) {
    if (typeof raw.recent_message_count !== 'number' || !Number.isInteger(raw.recent_message_count) || raw.recent_message_count < 1 || raw.recent_message_count > 500) return null;
    out.recent_message_count = raw.recent_message_count;
  }
  if (raw.selected_message_ids !== undefined && raw.selected_message_ids !== null) {
    if (!Array.isArray(raw.selected_message_ids) || raw.selected_message_ids.length > 500) return null;
    const ids: string[] = [];
    for (const id of raw.selected_message_ids) {
      const clean = validateSafeId(id);
      if (!clean) return null;
      ids.push(clean);
    }
    out.selected_message_ids = ids;
  }
  if (raw.generation_preset_id !== undefined && raw.generation_preset_id !== null) {
    const pid = validateSafeId(raw.generation_preset_id);
    if (!pid) return null;
    out.generation_preset_id = pid;
  }
  if (raw.prompt_template_id !== undefined && raw.prompt_template_id !== null) {
    const tid = validateSafeId(raw.prompt_template_id);
    if (!tid) return null;
    out.prompt_template_id = tid;
  }
  return out as ContextPreviewRequest;
}

export function validateSessionGenerateRequest(raw: unknown): SessionGenerateRequest | null {
  if (!isRecord(raw)) return null;
  const content = validateSafeText(raw.content, 1, SESSION_LIMITS.MESSAGE_CONTENT_MAX);
  if (!content || !content.trim()) return null;

  const out: Record<string, unknown> = { content };
  if (raw.expected_revision !== undefined && raw.expected_revision !== null) {
    const rev = validateRevision(raw.expected_revision);
    if (!rev) return null;
    out.expected_revision = rev;
  }
  if (raw.generation_preset_id !== undefined && raw.generation_preset_id !== null) {
    const pid = validateSafeId(raw.generation_preset_id);
    if (!pid) return null;
    out.generation_preset_id = pid;
  }
  if (raw.prompt_template_id !== undefined && raw.prompt_template_id !== null) {
    const tid = validateSafeId(raw.prompt_template_id);
    if (!tid) return null;
    out.prompt_template_id = tid;
  }
  if (raw.context_strategy !== undefined && raw.context_strategy !== null) {
    if (typeof raw.context_strategy !== 'string' || !CONTEXT_STRATEGIES.has(raw.context_strategy as ContextStrategy)) return null;
    out.context_strategy = raw.context_strategy;
  }
  if (raw.recent_message_count !== undefined && raw.recent_message_count !== null) {
    if (typeof raw.recent_message_count !== 'number' || !Number.isInteger(raw.recent_message_count) || raw.recent_message_count < 1 || raw.recent_message_count > 500) return null;
    out.recent_message_count = raw.recent_message_count;
  }
  if (raw.selected_message_ids !== undefined && raw.selected_message_ids !== null) {
    if (!Array.isArray(raw.selected_message_ids) || raw.selected_message_ids.length > 500) return null;
    const ids: string[] = [];
    for (const id of raw.selected_message_ids) {
      const clean = validateSafeId(id);
      if (!clean) return null;
      ids.push(clean);
    }
    out.selected_message_ids = ids;
  }
  return out as unknown as SessionGenerateRequest;
}
