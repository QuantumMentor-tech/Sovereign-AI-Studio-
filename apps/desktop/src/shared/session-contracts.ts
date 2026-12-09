/**
 * Shared local generation session, message, and context-plan contracts — Step 35.
 * Local-only persistence in sovereign.sqlite3. No attachments, tools, or streaming.
 */

export type SessionStatus = 'active' | 'archived';
export type ContextStrategy = 'automatic-window' | 'recent-messages' | 'manual-selection';
export type MessageRole = 'system' | 'user' | 'assistant';
export type MessageStatus = 'committed' | 'superseded';
export type TokenEstimateConfidence = 'verified' | 'reported' | 'inferred' | 'unknown';

export const SESSION_LIMITS = {
  TITLE_MAX: 160,
  SYSTEM_INSTRUCTION_MAX: 16_000,
  MESSAGE_CONTENT_MAX: 32_000,
  MAX_PERSISTED_MESSAGES: 500,
  MAX_SESSIONS_PER_LIST: 100,
  MAX_CONTEXT_PREVIEW_MESSAGES: 500,
} as const;

export const LOCAL_PERSISTENCE_NOTICE_TEXT =
  'Session prompts and completed responses are stored locally in the Sovereign database. ' +
  'They are not sent to external providers by this local-runtime feature.';

export interface GenerationSession {
  readonly session_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly model_id: string;
  readonly model_profile_id: string;
  readonly title: string;
  readonly system_instruction: string | null;
  readonly prompt_template_id: string | null;
  readonly generation_preset_id: string | null;
  readonly context_strategy: ContextStrategy;
  readonly status: SessionStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
  readonly last_message_at: string | null;
}

export interface GenerationSessionListResponse {
  readonly sessions: readonly GenerationSession[];
  readonly total: number;
}

export interface GenerationSessionListFilter {
  readonly project_id?: string;
  readonly workspace_id?: string;
  readonly model_id?: string;
  readonly search?: string;
  readonly include_archived?: boolean;
  readonly limit?: number;
}

export interface GenerationSessionCreateRequest {
  readonly project_id: string;
  readonly workspace_id?: string | null;
  readonly model_id: string;
  readonly model_profile_id: string;
  readonly title?: string;
  readonly system_instruction?: string | null;
  readonly prompt_template_id?: string | null;
  readonly generation_preset_id?: string | null;
  readonly context_strategy?: ContextStrategy;
}

export interface GenerationSessionUpdateRequest {
  readonly expected_revision: number;
  readonly workspace_id?: string | null;
  readonly clear_workspace?: boolean;
  readonly model_id?: string;
  readonly model_profile_id?: string;
  readonly title?: string;
  readonly system_instruction?: string | null;
  readonly clear_system_instruction?: boolean;
  readonly prompt_template_id?: string | null;
  readonly clear_prompt_template?: boolean;
  readonly generation_preset_id?: string | null;
  readonly clear_generation_preset?: boolean;
  readonly context_strategy?: ContextStrategy;
}

export interface SessionRevisionRequest {
  readonly expected_revision: number;
}

export interface SessionMessage {
  readonly message_id: string;
  readonly session_id: string;
  readonly role: MessageRole;
  readonly content: string;
  readonly sequence_number: number;
  readonly status: MessageStatus;
  readonly generation_run_id: string | null;
  readonly token_estimate: number;
  readonly token_estimate_confidence: TokenEstimateConfidence;
  readonly created_at: string;
  readonly updated_at: string;
}

export interface SessionMessageListResponse {
  readonly messages: readonly SessionMessage[];
  readonly total: number;
}

export interface ContextPreviewRequest {
  readonly draft_content?: string | null;
  readonly context_strategy?: ContextStrategy | null;
  readonly recent_message_count?: number | null;
  readonly selected_message_ids?: readonly string[] | null;
  readonly generation_preset_id?: string | null;
  readonly prompt_template_id?: string | null;
}

export interface ContextPlanResult {
  readonly effective_context_limit: number;
  readonly reserved_generation_tokens: number;
  readonly estimated_input_tokens: number;
  readonly remaining_tokens: number;
  readonly included_message_ids: readonly string[];
  readonly excluded_message_ids: readonly string[];
  readonly truncation_required: boolean;
  readonly warnings: readonly string[];
  readonly estimation_confidence: TokenEstimateConfidence;
}

export interface SessionGenerateRequest {
  readonly content: string;
  readonly expected_revision?: number | null;
  readonly generation_preset_id?: string | null;
  readonly prompt_template_id?: string | null;
  readonly context_strategy?: ContextStrategy | null;
  readonly recent_message_count?: number | null;
  readonly selected_message_ids?: readonly string[] | null;
}

export interface SessionGenerateQueuedResult {
  readonly job_id: string;
  readonly session_id: string;
  readonly status: 'queued';
}

export type SessionBridgeResult<T> = T | { readonly error: string };
