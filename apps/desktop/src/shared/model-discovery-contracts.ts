/**
 * Model discovery renderer-facing contracts — Step 32.
 * No paths. No raw file handles. No detector options from renderer.
 */

export type DiscoverySourceKind = 'single-file' | 'directory';
export type ModelPackageKind =
  | 'gguf'
  | 'safetensors-package'
  | 'transformers-package'
  | 'pytorch-checkpoint'
  | 'onnx-model'
  | 'unknown-model';
export type CandidateState = 'detected' | 'registered' | 'ignored' | 'invalid' | 'missing';
export type MetadataConfidence = 'verified' | 'reported' | 'inferred' | 'unknown';

/** Safe source token — no absolute path. */
export interface DiscoverySourceToken {
  readonly selection_token: string;
  readonly safe_name: string;
  readonly source_kind: DiscoverySourceKind;
  readonly expires_at: string;
}

/** Safe discovery run summary — no source path. */
export interface DiscoveryRunSummary {
  readonly discovery_run_id: string;
  readonly project_id: string;
  readonly workspace_id: string | null;
  readonly source_kind: DiscoverySourceKind;
  readonly safe_source_name: string;
  readonly status: 'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled' | 'partial';
  readonly visited_entry_count: number;
  readonly candidate_count: number;
  readonly warning_count: number;
  readonly started_at: string;
  readonly completed_at: string | null;
  readonly created_by_job_id: string | null;
  readonly failure_code: string | null;
}

/** Safe candidate — no source path. */
export interface DiscoveryCandidateSummary {
  readonly candidate_id: string;
  readonly discovery_run_id: string;
  readonly package_kind: ModelPackageKind;
  readonly source_kind: DiscoverySourceKind;
  readonly safe_name: string;
  readonly format_label: string | null;
  readonly architecture_hint: string | null;
  readonly quantization_hint: string | null;
  readonly context_length: number | null;
  readonly parameter_count: number | null;
  readonly size_bytes: number | null;
  readonly shard_count: number | null;
  readonly runtime_compatibility: string[] | null;
  readonly metadata_confidence: MetadataConfidence;
  readonly candidate_state: CandidateState;
  readonly registered_model_id: string | null;
  readonly warnings: string[];
}

/** Model discovery metadata — safe. */
export interface DiscoveryMetadata {
  readonly model_id: string;
  readonly architecture_hint: string | null;
  readonly quantization_hint: string | null;
  readonly context_length: number | null;
  readonly parameter_count: number | null;
  readonly runtime_compatibility: string[];
  readonly metadata_confidence: MetadataConfidence;
}

/** Type guard for DiscoverySourceToken. */
export function isDiscoverySourceToken(value: unknown): value is DiscoverySourceToken {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v.selection_token === 'string' &&
    typeof v.safe_name === 'string' &&
    (v.source_kind === 'single-file' || v.source_kind === 'directory')
  );
}
