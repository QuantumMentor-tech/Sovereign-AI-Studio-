/**
 * Shared prompt template contracts — Step 35.
 * Plain text message fragments only. No executable expressions or paths.
 */

export type PromptTemplateKind = 'system' | 'instruction' | 'user';
export type PromptTemplateStatus = 'active' | 'archived';

export const PROMPT_TEMPLATE_LIMITS = {
  NAME_MIN: 1,
  NAME_MAX: 120,
  DESCRIPTION_MAX: 2_000,
  CONTENT_MIN: 1,
  CONTENT_MAX: 16_000,
} as const;

export interface PromptTemplate {
  readonly template_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly name: string;
  readonly description: string | null;
  readonly template_kind: PromptTemplateKind;
  readonly content: string;
  readonly status: PromptTemplateStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface PromptTemplateListResponse {
  readonly templates: readonly PromptTemplate[];
  readonly total: number;
}

export interface PromptTemplateListFilter {
  readonly project_id?: string;
  readonly workspace_id?: string;
  readonly template_kind?: PromptTemplateKind;
  readonly include_archived?: boolean;
  readonly limit?: number;
}

export interface PromptTemplateCreateRequest {
  readonly project_id: string;
  readonly workspace_id?: string | null;
  readonly name: string;
  readonly description?: string | null;
  readonly template_kind: PromptTemplateKind;
  readonly content: string;
}

export interface PromptTemplateUpdateRequest {
  readonly expected_revision: number;
  readonly workspace_id?: string | null;
  readonly name?: string;
  readonly description?: string | null;
  readonly template_kind?: PromptTemplateKind;
  readonly content?: string;
}

export interface PromptTemplateRevisionRequest {
  readonly expected_revision: number;
}
