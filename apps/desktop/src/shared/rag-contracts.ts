export type RagMode = "disabled" | "manual" | "automatic-local" | "automatic-with-approved-external";

export interface RagSettings {
  settings_id: string;
  default_rag_mode: RagMode;
  allow_query_rewriting: boolean;
  allow_external_transfer: boolean;
  max_evidence_budget_ratio: number;
  hard_evidence_budget_ratio: number;
  revision: number;
  updated_at: string;
}

export interface RagRunRecord {
  rag_run_id: string;
  session_id: string | null;
  task_request_id: string | null;
  project_id: string | null;
  workspace_id: string | null;
  rag_mode: RagMode;
  retrieval_mode: string;
  collection_count: number;
  source_count: number;
  evidence_count: number;
  memory_count: number;
  target_kind: string;
  target_id: string;
  state: string;
  duration_ms: number;
  citation_count: number;
  unsupported_claim_count: number;
  warning_count: number;
  created_at: string;
  completed_at: string | null;
}
