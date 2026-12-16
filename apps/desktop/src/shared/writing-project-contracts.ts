export type WritingProjectStatus =
  | "idea"
  | "planning"
  | "outline-review"
  | "drafting"
  | "editorial-review"
  | "fact-check"
  | "ready-for-user-review"
  | "publication-ready-draft"
  | "archived";

export interface WritingProjectRecord {
  writing_project_id: string;
  project_id: string;
  workspace_id: string;
  title: string;
  content_type: string;
  purpose: string;
  audience_profile_id?: string | null;
  style_guide_id?: string | null;
  language: string;
  status: WritingProjectStatus;
  target_length: number;
  source_policy: string;
  citation_policy: string;
  revision: number;
  created_at: string;
  updated_at: string;
}
