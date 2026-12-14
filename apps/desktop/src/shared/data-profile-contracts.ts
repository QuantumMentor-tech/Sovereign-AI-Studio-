export interface InferredFieldSchema {
  field: string;
  inferred_type: string;
  confidence: string;
  null_count: number;
}

export interface DataProfileRecord {
  profile_id: string;
  workspace_root_id: string;
  safe_filename: string;
  format: string;
  record_count: number;
  field_count: number;
  schema: InferredFieldSchema[];
  null_counts: Record<string, number>;
  duplicate_count: number;
  validation_warnings: string[];
  content_digest: string;
  profile_revision: number;
  created_at: string;
}
