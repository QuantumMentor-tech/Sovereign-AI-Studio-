export interface ResearchSourceRecord {
  research_source_id: string;
  research_project_id: string;
  source_type: string;
  source_category: string;
  title: string;
  publisher: string;
  authors: string[];
  safe_url_display?: string | null;
  source_revision: string;
  quality_dimensions: Record<string, string>;
  freshness_state: string;
  access_state: string;
  status: string;
  warnings: string[];
}
