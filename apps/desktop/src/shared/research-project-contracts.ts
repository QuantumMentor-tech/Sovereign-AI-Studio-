export type ResearchProjectStatus =
  | "draft"
  | "planning"
  | "awaiting-plan-approval"
  | "researching"
  | "source-review"
  | "evidence-review"
  | "synthesis"
  | "report-review"
  | "completed"
  | "completed-with-warnings"
  | "cancelled"
  | "failed"
  | "archived";

export interface ResearchProjectRecord {
  research_project_id: string;
  project_id: string;
  workspace_id: string;
  title: string;
  description: string;
  research_type: string;
  risk_level: string;
  status: ResearchProjectStatus;
  research_question_id?: string | null;
  citation_style: string;
  revision: number;
  created_at: string;
  updated_at: string;
}
