export type IngestionJobState =
  | "created"
  | "validating"
  | "queued"
  | "parsing"
  | "normalizing"
  | "extracting"
  | "persisting"
  | "finalizing"
  | "cancelling"
  | "cancelled"
  | "completed"
  | "failed"
  | "interrupted";

export interface IngestionJobRecord {
  job_id: string;
  knowledge_collection_id: string;
  source_id: string;
  source_revision_id: string;
  state: IngestionJobState;
  current_stage: string;
  sections_extracted: number;
  tables_extracted: number;
  warnings: string[];
  error_message: string | null;
  cancel_requested: boolean;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}
