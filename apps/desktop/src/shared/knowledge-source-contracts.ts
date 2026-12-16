export type KnowledgeSourceType =
  | "workspace-file"
  | "artifact-record"
  | "user-selected-local-file"
  | "approved-browser-source-export"
  | "approved-productivity-export"
  | "manual-text";

export interface LocalSourceSelectionToken {
  selection_token: string;
  safe_filename: string;
  detected_format: string;
  size_bytes: number;
  expires_at: string;
}

export interface KnowledgeSourceRecord {
  source_id: string;
  knowledge_collection_id: string;
  project_id: string | null;
  workspace_id: string | null;
  source_type: KnowledgeSourceType;
  safe_name: string;
  detected_format: string;
  size_bytes: number;
  source_digest: string;
  active_revision_id: string | null;
  status: string;
  duplicate_state: string;
  sensitivity_label: string;
  has_credentials: boolean;
  revision: number;
  created_at: string;
  updated_at: string;
}
