/**
 * Shared generation preset contracts — Step 35.
 * Strict numeric bounds and stop-sequence limits. No arbitrary CLI flags.
 */

export type GenerationPresetStatus = 'active' | 'archived';
export type ParameterCompatibilityState =
  | 'supported'
  | 'partially-supported'
  | 'unsupported'
  | 'unknown';

export const GENERATION_PRESET_LIMITS = {
  NAME_MIN: 1,
  NAME_MAX: 120,
  DESCRIPTION_MAX: 2_000,
  TEMPERATURE_MIN: 0.0,
  TEMPERATURE_MAX: 2.0,
  TOP_P_MIN_EXCLUSIVE: 0.0,
  TOP_P_MAX: 1.0,
  TOP_K_MIN: 0,
  TOP_K_MAX: 500,
  REPETITION_PENALTY_MIN: 0.5,
  REPETITION_PENALTY_MAX: 2.0,
  MAX_NEW_TOKENS_MIN: 1,
  MAX_NEW_TOKENS_MAX: 2_048,
  SEED_MIN: 0,
  SEED_MAX: 2_147_483_647,
  STOP_SEQUENCES_MAX: 8,
  STOP_SEQUENCE_LENGTH_MAX: 128,
} as const;

export interface GenerationPreset {
  readonly preset_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly name: string;
  readonly description: string | null;
  readonly temperature: number;
  readonly top_p: number;
  readonly top_k: number;
  readonly repetition_penalty: number;
  readonly maximum_new_tokens: number;
  readonly seed: number | null;
  readonly stop_sequences: readonly string[];
  readonly status: GenerationPresetStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface GenerationPresetListResponse {
  readonly presets: readonly GenerationPreset[];
  readonly total: number;
}

export interface GenerationPresetListFilter {
  readonly project_id?: string;
  readonly workspace_id?: string;
  readonly include_archived?: boolean;
  readonly limit?: number;
}

export interface GenerationPresetCreateRequest {
  readonly project_id: string;
  readonly workspace_id?: string | null;
  readonly name: string;
  readonly description?: string | null;
  readonly temperature: number;
  readonly top_p: number;
  readonly top_k: number;
  readonly repetition_penalty: number;
  readonly maximum_new_tokens: number;
  readonly seed?: number | null;
  readonly stop_sequences?: readonly string[];
}

export interface GenerationPresetUpdateRequest {
  readonly expected_revision: number;
  readonly workspace_id?: string | null;
  readonly name?: string;
  readonly description?: string | null;
  readonly temperature?: number;
  readonly top_p?: number;
  readonly top_k?: number;
  readonly repetition_penalty?: number;
  readonly maximum_new_tokens?: number;
  readonly seed?: number | null;
  readonly clear_seed?: boolean;
  readonly stop_sequences?: readonly string[];
}

export interface GenerationPresetRevisionRequest {
  readonly expected_revision: number;
}

export interface PresetCompatibilityRequest {
  readonly runtime_adapter_id: string;
  readonly model_profile_id?: string | null;
}

export interface ParameterSupportEntry {
  readonly parameter: string;
  readonly state: ParameterCompatibilityState;
  readonly note: string | null;
}

export interface PresetCompatibilityResult {
  readonly preset_id: string;
  readonly runtime_adapter_id: string;
  readonly overall_state: ParameterCompatibilityState;
  readonly parameters: readonly ParameterSupportEntry[];
  readonly warnings: readonly string[];
}
