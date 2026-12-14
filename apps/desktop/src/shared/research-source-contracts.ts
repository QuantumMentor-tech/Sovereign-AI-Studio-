export type SourceSetStatus = "active" | "archived";
export type FreshnessState = "current" | "possibly-stale" | "stale" | "unknown";
export type ExtractionConfidence = "high" | "medium" | "low" | "unknown";

export interface CreateSourceSetRequest {
  project_id: string;
  title: string;
  description?: string;
  workspace_id?: string | null;
  task_request_id?: string | null;
  plan_id?: string | null;
}

export interface SourceSetRecord {
  source_set_id: string;
  project_id: string;
  workspace_id: string | null;
  task_request_id: string | null;
  plan_id: string | null;
  title: string;
  description: string;
  status: SourceSetStatus;
  source_count: number;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface ResearchSourceRecord {
  source_id: string;
  source_set_id: string;
  normalized_url: string;
  display_url: string;
  hostname: string;
  title: string;
  description: string;
  author: string;
  published_at: string | null;
  modified_at: string | null;
  retrieved_at: string;
  content_type: string;
  content_digest: string;
  extraction_confidence: ExtractionConfidence;
  freshness_state: FreshnessState;
  robots_state: string;
  citation_state: string;
  revision: number;
}
