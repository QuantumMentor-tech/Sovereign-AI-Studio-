export type SessionMemoryMode =
  | "disabled"
  | "history-only"
  | "summary-enabled"
  | "structured-session-memory";

export interface SessionMemorySettings {
  session_id: string;
  project_id: string;
  workspace_id: string | null;
  memory_mode: SessionMemoryMode;
  compaction_policy: string;
  external_extraction: boolean;
  retention_days: number;
  archived: boolean;
  revision: number;
  updated_at: string;
}

export interface SessionMemoryItemRecord {
  memory_item_id: string;
  project_id: string;
  workspace_id: string | null;
  session_id: string;
  memory_type: string;
  title: string;
  safe_summary: string;
  structured_value: Record<string, unknown>;
  source_message_ids: string[];
  confidence: string;
  verification_state: string;
  sensitivity_category: string;
  status: string;
  revision: number;
  created_at: string;
  updated_at: string;
  expires_at: string | null;
}

export interface SessionMemoryCandidateRecord {
  candidate_id: string;
  project_id: string;
  workspace_id: string | null;
  session_id: string;
  memory_type: string;
  title: string;
  safe_summary: string;
  source_message_ids: string[];
  confidence: string;
  verification_state: string;
  sensitivity_category: string;
  status: string;
  revision: number;
  created_at: string;
  updated_at: string;
}
