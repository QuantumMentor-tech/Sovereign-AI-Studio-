export type OriginalityState =
  | "low-overlap"
  | "moderate-overlap"
  | "high-overlap"
  | "unknown";

export interface DraftRecord {
  draft_id: string;
  writing_project_id: string;
  outline_id?: string | null;
  current_revision: number;
  status: string;
  content: string;
  content_digest: string;
  change_summary: string;
  editorial_state: string;
  citation_state: string;
  originality_state: OriginalityState;
  created_at: string;
  updated_at: string;
}
