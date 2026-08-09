/**
 * Registry renderer-facing contracts — Step 28.
 * No source paths. No full file paths. Safe metadata only.
 */

export type RegistryEntityKind = 'model' | 'dataset' | 'artifact';
export type RegistrySourceMode = 'metadata-only' | 'local-file';
export type RegistryAvailabilityState = 'available' | 'missing' | 'unknown';
export type RegistryStatus = 'active' | 'archived';

export type ModelFormat = 'gguf' | 'safetensors' | 'pytorch' | 'onnx' | 'other';
export type DatasetFormat = 'jsonl' | 'json' | 'csv' | 'parquet' | 'text' | 'other';
export type ArtifactType = 'document' | 'image' | 'archive' | 'configuration' | 'report' | 'other';

// ── Model ──────────────────────────────────────────────────────────────────

export interface ModelSnapshot {
  readonly model_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly name: string;
  readonly description: string | null;
  readonly model_family: string | null;
  readonly model_format: ModelFormat;
  readonly parameter_count: number | null;
  readonly quantization: string | null;
  readonly source_mode: RegistrySourceMode;
  readonly source_name: string | null;
  readonly size_bytes: number | null;
  readonly availability_state: RegistryAvailabilityState;
  readonly status: RegistryStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface ModelCreateRequest {
  readonly project_id: string;
  readonly workspace_id?: string | null;
  readonly name: string;
  readonly description?: string | null;
  readonly model_family?: string | null;
  readonly model_format: ModelFormat;
  readonly parameter_count?: number | null;
  readonly quantization?: string | null;
  readonly source_mode: RegistrySourceMode;
  readonly selection_token?: string | null;  // renderer sends token, not path
}

// ── Dataset ────────────────────────────────────────────────────────────────

export interface DatasetSnapshot {
  readonly dataset_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly name: string;
  readonly description: string | null;
  readonly dataset_format: DatasetFormat;
  readonly license_label: string | null;
  readonly record_count: number | null;
  readonly source_mode: RegistrySourceMode;
  readonly source_name: string | null;
  readonly size_bytes: number | null;
  readonly availability_state: RegistryAvailabilityState;
  readonly status: RegistryStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface DatasetCreateRequest {
  readonly project_id: string;
  readonly workspace_id?: string | null;
  readonly name: string;
  readonly description?: string | null;
  readonly dataset_format: DatasetFormat;
  readonly license_label?: string | null;
  readonly record_count?: number | null;
  readonly source_mode: RegistrySourceMode;
  readonly selection_token?: string | null;
}

// ── Artifact ───────────────────────────────────────────────────────────────

export interface ArtifactSnapshot {
  readonly artifact_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly name: string;
  readonly description: string | null;
  readonly artifact_type: ArtifactType;
  readonly media_type: string | null;
  readonly source_mode: RegistrySourceMode;
  readonly source_name: string | null;
  readonly size_bytes: number | null;
  readonly availability_state: RegistryAvailabilityState;
  readonly status: RegistryStatus;
  readonly revision: number;
  readonly created_at: string;
  readonly updated_at: string;
  readonly archived_at: string | null;
}

export interface ArtifactCreateRequest {
  readonly project_id: string;
  readonly workspace_id?: string | null;
  readonly name: string;
  readonly description?: string | null;
  readonly artifact_type: ArtifactType;
  readonly media_type?: string | null;
  readonly source_mode: RegistrySourceMode;
  readonly selection_token?: string | null;
}

// ── Common list response ───────────────────────────────────────────────────

export interface RegistryListResponse<T> {
  readonly items: readonly T[];
  readonly count: number;
}

// ── Source selection token (renderer receives this — never the path) ────────

export interface SourceSelectionResult {
  readonly selection_token: string;
  readonly safe_name: string;
  readonly size_bytes: number;
  readonly detected_extension: string;
  readonly entity_kind: RegistryEntityKind;
  readonly expires_at: string;
}

export interface SourceSelectionCancelled {
  readonly cancelled: true;
}

export type SourceSelectionOutcome = SourceSelectionResult | SourceSelectionCancelled;

export function isSourceSelectionResult(v: unknown): v is SourceSelectionResult {
  if (typeof v !== 'object' || v === null) return false;
  const r = v as Record<string, unknown>;
  return typeof r['selection_token'] === 'string' && typeof r['safe_name'] === 'string';
}

// ── Registry update/status ─────────────────────────────────────────────────

export interface RegistryUpdateRequest {
  readonly name?: string | null;
  readonly description?: string | null;
  readonly expected_revision: number;
  readonly selection_token?: string | null;
}

export type RegistryStatusOperation = 'archive' | 'restore';

// ── Query ──────────────────────────────────────────────────────────────────

export interface RegistryListQuery {
  readonly project_id: string;
  readonly status?: RegistryStatus;
  readonly q?: string;
  readonly limit?: number;
}
